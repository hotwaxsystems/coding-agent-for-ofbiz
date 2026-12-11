# D1-bom: Bill of materials services (trunk 9a8596393f)

Path keys (all under the trunk applications folder):
- SD  = manufacturing/servicedef/services_bom.xml
- SM  = manufacturing/minilang/bom/BomSimpleMethods.xml
- BS  = manufacturing/src/main/java/org/apache/ofbiz/manufacturing/bom/BOMServices.java
- BT  = .../bom/BOMTree.java, BN = .../bom/BOMNode.java, BH = .../bom/BOMHelper.java (same dir as BS)
- BMS = manufacturing/src/main/groovy/org/apache/ofbiz/manufacturing/api/BomManagementServices.groovy
- SE  = manufacturing/servicedef/secas.xml
- PS  = product/servicedef/services.xml
- ENT = datamodel/entitydef/product-entitymodel.xml
- SEED = datamodel/data/seed/ProductSeedData.xml

## 1. Services

BOM line entity is ProductAssoc. PK: productId (parent), productIdTo (component), productAssocTypeId, fromDate (ENT:2941-2957).
Other fields: thruDate, sequenceNum, reason, quantity, scrapFactor, instruction, routingWorkEffortId, estimateCalcMethod, recurrenceInfoId (ENT:2945-2953).
BOM types: MANUF_COMPONENT and ENGINEER_COMPONENT, both parentTypeId=PRODUCT_COMPONENT (SEED:80-81, rows named "Manufacturing/Engineering Bill of Materials").

Write services
- createBOMAssoc: engine simple, SD:28-35, impl SM:24-68, auth=true.
  - Permission: manufacturingPermissionService CREATE (SD:31) = MANUFACTURING_CREATE or _ADMIN (framework/common/.../CommonPermissionServices.groovy:48; permission ids ManufacturingSecurityPermissionSeedData.xml:23-27).
  - IN required: productId, productIdTo, productAssocTypeId (pk, SD:32). IN optional: fromDate (override SD:34), thruDate, sequenceNum, quantity, scrapFactor, instruction, routingWorkEffortId, estimateCalcMethod, reason, recurrenceInfoId (nonpk, SD:33).
  - OUT: none declared; the nested createProductAssoc result is not mapped. Error text comes back in errorMessage/responseMessage.
- createProductAssoc: entity-auto create, PS:229-233, permission productGenericPermission CREATE = CATALOG_CREATE/_ADMIN (ProductServicesScript.groovy:572-579).
- updateProductAssoc: entity-auto update, PS:234-238, UPDATE permission = CATALOG_UPDATE/_ADMIN. IN required: full pk incl. fromDate and productAssocTypeId (PS:236); all nonpk optional (PS:237). OUT: none.
- deleteProductAssoc: entity-auto delete, PS:239-242, DELETE permission; IN pk only.
- copyBOMAssocs: simple, SD:36-44, impl SM:70-89. IN required: productId (source), productAssocTypeId, copyToProductId (SD:40-41). fromDate and productIdTo are optional (SD:42-43); productIdTo narrows which source lines copy (SM:76-78). Only lines active now are copied (SM:80). OUT: none; each createBOMAssoc runs with break-on-error=false (SM:87), so failed lines are skipped silently.
- removeBomAssociation (SD:220-236, BMS:236-239) and removeBomParentAssociation (SD:237-253, BMS:241-244): groovy, UPDATE permission. IN required: productId, productIdTo (or componentProductId for the parent form), fromDate. Optional productAssocTypeId, defaulting to MANUF_COMPONENT (BMS:247). OUT: removed, productId, parentProductId, productIdTo, componentProductId, productAssocTypeId, fromDate, thruDate (SD:228-235).
- Rules: addProductManufacturingRule SD:57-66 / SM:145-161, updateProductManufacturingRule SD:46-55 / SM:133-143, deleteProductManufacturingRule SD:68-72 / SM:163-174. These check MANUFACTURING_CREATE/_UPDATE/_DELETE inline (SM:146,134,164). Entity ProductManufacturingRule (datamodel/entitydef/manufacturing-entitymodel.xml:43).

Read services (all engine java in BS)
- getBOMTree: SD:107-117, BS:295-331, use-transaction=false (SD:108). IN required: productId, bomType. Optional: type (Integer, default 0 at BS:306-308), fromDate (String in def; BS:333-340 converts to Timestamp, bad value silently becomes null then now, BS:310-313), quantity, amount. OUT: tree (BOMTree).
- getManufacturingComponents: SD:119-130, BS:349-438. IN required: productId. Optional: quantity (default 1, BS:361-363), amount (default 0), fromDate (String parsed with Timestamp.valueOf, failure swallowed, BS:369-377), excludeWIPs (default TRUE, BS:378-380). OUT: components (List<BOMNode>), componentsMap (list of {product, quantity}, BS:429-436), workEffortId (routing id, only set if routing found, BS:423-425).
- getNotAssembledComponents: SD:140-148, BS:440-488. Same IN style. OUT: notAssembledComponents (nodes where isManufactured() is false, BS:481-485).
- getProductsInPackages: SD:132-139, BS:776. OUT productsInPackages.
- getMaxDepth: SD:74-81, BS:66-109. IN productId required; bomType optional (null = every child type of PRODUCT_COMPONENT, BS:78-88). OUT depth (Long).
- searchDuplicatedAncestor: SD:97-105, BS:261-283, BH:104-137. IN productId, productIdTo, productAssocTypeId required. OUT duplicatedProductAssoc (null if none).
- updateLowLevelCode: SD:83-90, BS:119-207. IN productIdTo required (it reads that name as the product, BS:123); alsoComponents, alsoVariants default TRUE (BS:126-132). OUT lowLevelCode.
- initLowLevelCode: SD:92-95, BS:215-251, timeout 7200. Resets every Product.billOfMaterialLevel to 0 then recomputes (BS:225-237).
- API wrappers (groovy, VIEW permission): findBomProducts SD:150-171 / BMS:38-104; getBomSnapshot SD:190-219 / BMS:106-138; runBomSimulation SD:254-273 / BMS:284-357; findBomTypes SD:291-307 / BMS:359-390. REST map: manufacturing/api/bom-management.rest.xml:26-83 (POST/PUT/DELETE on /{productId}/components bind to createBOMAssoc / updateProductAssoc / removeBomAssociation, lines 55-66; copy at 79-82).

Explosion types (BT:43-46, int passed as `type`)
- 0 EXPLOSION: full downward tree. 1 EXPLOSION_SINGLE_LEVEL: only direct children (loadChildren switch has no case 1, BN:130-141, so no recursion). 2 EXPLOSION_MANUFACTURING: recurse only into nodes that are not warehouse managed (BN:134-139). 3 IMPLOSION: upward where-used via loadParents (BT:144-145, BN:330-365).
- Fixed types used by wrappers: getManufacturingComponents = MANUF_COMPONENT + type 1 (BS:388); getNotAssembledComponents = MANUF_COMPONENT + type 2 (BS:473).

## 2. Call order (business flow)
1. Products exist (Product rows for parent and each component). No service check; see 4.
2. createBOMAssoc {productId: parent, productIdTo: comp, productAssocTypeId: MANUF_COMPONENT, quantity: n, userLogin}. Add optional fromDate, sequenceNum, scrapFactor (percent), routingWorkEffortId. Repeat per component.
3. SECA runs updateLowLevelCode for MANUF_COMPONENT (SE:34-37), so the component's Product.billOfMaterialLevel (and its descendants') is current when step 2 returns. The parent's level is not touched.
4. Change a line: updateProductAssoc {productId, productIdTo, productAssocTypeId, fromDate (the original), quantity|scrapFactor|sequenceNum|...}. Keep the original fromDate: it is part of the PK.
5. End-date a line: updateProductAssoc {pk..., thruDate: now}, or removeBomAssociation {productId, productIdTo, fromDate}, which does exactly that with thruDate = now (BMS:255-263). Replace a line by end-dating the old one and calling createBOMAssoc with a new fromDate.
6. Read: getBOMTree {productId, bomType, type, quantity, fromDate} then tree.print(list) (BT:278-280); or getManufacturingComponents {productId, quantity} for the first level plus routing id.
7. Production run consumers call getManufacturingComponents {productId, quantity} (ProductionRunServices.java:249-253), MRP calls it with excludeWIPs=false (MrpServices.java:1346-1348).

## 3. Rows written
- createBOMAssoc -> createProductAssoc -> one ProductAssoc row: pk (productId, productIdTo, productAssocTypeId, fromDate) plus all nonpk params passed (SM:66-67). fromDate = now if absent (SM:25-27). No status id. productAssocTypeId is whatever the caller passes; the service does not check it is a BOM type.
- SECA side effect for MANUF_COMPONENT: Product.billOfMaterialLevel of productIdTo (the component, not the parent) is set to the max depth of its own MANUF_COMPONENT subtree (BS:123,137-142,166-167); with alsoComponents TRUE (default) every descendant whose level < node depth is raised (BS:177-187); with alsoVariants TRUE every PRODUCT_VARIANT child gets the same level (BS:189-199). Level also not lower than a virtual parent's level (BS:145-165).
- updateProductAssoc: updates only the passed nonpk fields on the existing row. thruDate set = line ended. No SECA fires (SE has only createBOMAssoc and deleteProductAssoc, SE:34-41), so billOfMaterialLevel is not recomputed.
- deleteProductAssoc: hard delete of the row; SECA recomputes level for MANUF_COMPONENT (SE:38-41).
- copyBOMAssocs: one createBOMAssoc per active source row (SM:79-87): copy keeps quantity/scrapFactor/etc through set-service-fields (SM:82); sets productId = copyToProductId (SM:83); fromDate = caller's fromDate if given (SM:84-86) else each row keeps its source fromDate (set-service-fields copies pk).
- Read services write nothing, except updateLowLevelCode/initLowLevelCode (Product.billOfMaterialLevel).
- scrapFactor semantics: percent. Stored 5 means multiplier 1.05; negative is salvage; outside (-100,100) it is ignored with a warning and treated as 1 (BN:213-224). Null scrapFactor -> multiplier 1 (NPE swallowed, BN:225-227).
- Quantity semantics: node quantity = parentQuantity x ProductAssoc.quantity x scrap multiplier (BN:465). null quantity -> multiplier 1 (BN:209-212). estimateCalcMethod, when set to a CustomMethod, replaces this formula with the service's `quantity` result (BN:429-463).

## 4. Preconditions and failure modes
- productId == productIdTo: error ManufacturingBomProductCannotBeComponentOfItself, SM:29-35.
- Same pk already exists: "Value found, cannot create a new one", SM:37-46 (so the same fromDate twice fails; a new fromDate does not).
- Loop: searchDuplicatedAncestor finds an ancestor of productId inside productIdTo's tree; error ManufacturingDuplicatedComponentInBOM ("The following association could cause loops: {0} --> {1}"), SM:48-65, BH:109-137. It walks only the where-used parents of productId (BH:119-135), so a productId with no parents is never flagged, and a component shared by two parents is allowed.
- Permissions: caller needs MANUFACTURING_CREATE (outer, SD:31) and CATALOG_CREATE (inner createProductAssoc, PS:230). removeBom* need MANUFACTURING_UPDATE (SD:223,240) and CATALOG_UPDATE (inner updateProductAssoc). SUPER group holds both ADMINs (ManufacturingSecurityPermissionSeedData.xml:30, ProductSecurityPermissionSeedData.xml:41).
- Missing required key on updateProductAssoc: service validation error on pk (PS:236). removeBomAssociation with no matching row: ManufacturingBomAssociationNotFound "BOM association was not found." (BMS:252-254).
- getBOMTree with a product id that does not exist: no error. BOMTree constructor returns with root == null (BT:118), tree.print adds nothing (BT:268). Missing bomType fails service validation (SD:113); inside BOMTree, null bomType also returns early (BT:89).
- getManufacturingComponents with an unknown product and no routing: tree.getRoot() is null at BS:410, NullPointerException (only GenericServiceException is caught, BS:420).
- Facility, routing and inventory are not required by any BOM service. A routing is optional: workEffortId comes back only if getProductRouting (ignoreDefaultRouting=Y) finds one for the product (BS:402-407), else a second lookup for the tree root's product, e.g. the virtual product, without that flag (BS:408-416).
- Date window: every read uses filterByDate(fromDate) on ProductAssoc.fromDate/thruDate (BN:106-110, BT:170, BH:122). A line with thruDate <= the read date is invisible; a future fromDate is invisible.
- Variant fallback: a variant with no BOM uses its virtual product's BOM (BT:123-138). PRODUCT_MANUFACTURED assoc substitutes the product (BT:112-117, 166-171).
- Virtual component: BN:230-246 substitutes a variant via ProductManufacturingRule (operator "OR" only, BN:178, 197), else getProductVariant with the root's STANDARD_FEATURE features (BN:287-306).

## 5. How trunk's own tests call it
- No trunk test calls createBOMAssoc, getBOMTree, getManufacturingComponents or updateProductAssoc directly. grep over manufacturing/src/test and testdef finds only the two items below.
- manufacturing/src/test/groovy/.../api/BomManagementServicesTests.groovy:31-103 tests only sort helpers (bomProductOrderBy, bomTypeOrderBy), error return for a bad sort (64-72) and REST paging links (81-103). It does not run any BOM service against data.
- BOM rows are made by data, not by service: testdef/data/InventoryIssuanceTestData.xml:45-49 (ProductAssoc MANUF_COMPONENT, fromDate 2020-01-01 00:00:00.0, quantity 2.0/1.0/1.0/1.0; products at lines 36-42 productTypeId FINISHED_GOOD, isVirtual N, isVariant N). Chain case: II_PROD_CHAIN -> II_MAT_D_PRODUCED -> II_MAT_E_RAW.
- InventoryIssuanceTests.groovy:1037-1040 storeProductAssoc uses delegator.makeValue + createOrStore, and 1042-1055 builds the same chain with Timestamp.valueOf('2020-01-01 00:00:00'). Consequence: those rows bypass createBOMAssoc, so the SECA never runs and billOfMaterialLevel stays unset.
- Indirect calls: production run creation calls getManufacturingComponents (ProductionRunServices.java:253); cost calc CostServices.groovy:273 calls it with productId only.
- Demo data shape for reference: datamodel/data/demo/OrderDemoData.xml:792-794 (MANUF_COMPONENT) and 811-813 (PRODUCT_COMPONENT kit); AccountingDemoData.xml:1607-1608 (sequenceNum 10/20).

## 6. Pitfalls
1. updateLowLevelCode takes productIdTo, not productId (SD:86, BS:123). Calling it with the parent id fails validation; the SECA works because createBOMAssoc has productIdTo in its context.
2. End-dating does not recompute billOfMaterialLevel: only create and delete trigger it (SE:34-41). After updateProductAssoc/removeBomAssociation call updateLowLevelCode {productIdTo: component} yourself if levels matter.
3. fromDate is part of the PK. createBOMAssoc defaults it to now (SM:25-27), so a caller that does not store it cannot later update or end-date the line. Read it back with a find on ProductAssoc, or pass your own fromDate.
4. The duplicate check is on the full pk including fromDate (SM:38-46), not on (productId, productIdTo). Two open lines for the same component can exist if fromDates differ. Check for an active line before create.
5. scrapFactor is a percent, not a multiplier (BN:216-224). 5 -> 1.05; 150 -> ignored.
6. getManufacturingComponents returns only first-level children (type 1 at BS:388) and drops the root (BS:392). For all levels use getBOMTree type 0 then print.
7. getManufacturingComponents excludes WIP product types by default (BS:378-380, BN:474-476). Pass excludeWIPs=false (as MrpServices.java:1347 does) when WIP lines must show.
8. print(list) with no flag lists every node including the root at depth 0 (BT:278-280). print(list, int) and print(list, boolean) pass excludeWIPs = true / given (BT:257-259, 287-289). BMS:319 filters depth > 0 for components.
9. Quantities are only computed during print: BN.getQuantity() is 0 until tree.print runs (BN:84, 465). Set root quantity through getBOMTree quantity IN (BS:322-324) before printing.
10. getBOMTree fromDate is declared String (SD:112) but the groovy wrappers pass a Timestamp (BMS:141-147); both work because BS:333-340 converts. getManufacturingComponents has no such converter: Timestamp.valueOf(String) at BS:371 swallows errors and falls back to now. Format "yyyy-mm-dd hh:mm:ss[.f]".
11. loadChildren adds a null into childrenNodes when the configurator discards a node (BN:143), and print with excludeWIPs=true reads the product before the null check (BN:474 vs 477). A virtual component dropped by a rule with a blank productIdInSubst (BN:180-182) can NPE getManufacturingComponents (default excludeWIPs=true).
12. createBOMAssoc returns no OUT params; read the row back by pk. Its ECA runs on commit of the call, in the same request.
13. REST DELETE /{productId}/components takes the full pk from query params (fromDate required, SD:227). It sets thruDate = now, not delete (BMS:255). The hard delete is deleteProductAssoc and fires the SECA.
14. productAssocTypeId is not validated as a BOM type by createBOMAssoc or updateProductAssoc. Use MANUF_COMPONENT (what BS:138,170,388,473 and SE:35 hard-code); only types under PRODUCT_COMPONENT are listed by findBomTypes (BMS:372-374). ENGINEER_COMPONENT lines never feed production runs or llc.
15. getBomSnapshot and runBomSimulation default the type to MANUF_COMPONENT (BMS:117, 289) and the quantity to 1 (BMS:121, 293). runBomSimulation costs a component only if it has an EST_STD_% CostComponent or a SupplierProduct in the currency (BMS:497-521); no currencyUomId means every cost row MISSING_COST (BMS:468).
