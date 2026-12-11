# D8 Quick run, disassembly, run creation from BOM or order

Trunk 9a8596393f. Paths are under the trunk applications folder.
Abbreviations: SD = manufacturing/servicedef/services_production_run.xml.
PRS = manufacturing/src/main/java/org/apache/ofbiz/manufacturing/jobshopmgt/ProductionRunServices.java.
GRV = manufacturing/src/main/groovy/org/apache/ofbiz/manufacturing/jobshopmgt/ProductionRunServicesScript.groovy.
BN = manufacturing/src/main/java/org/apache/ofbiz/manufacturing/bom/BOMNode.java. BT = same dir, BOMTree.java.
TST = manufacturing/src/test/groovy/org/apache/ofbiz/manufacturing/test/ProductionRunTests.groovy.

## 1. Services
All seven are engine=java, auth=true, location org.apache.ofbiz.manufacturing.jobshopmgt.ProductionRunServices. None has a permission-service (SD:117,130,391,400,429,435,440). Only three services in SD have one: SD:30, SD:56, SD:85.

- quickRunProductionRunTask. Def SD:429. Impl PRS:3237. IN productionRunId, taskId (both required). OUT none (success or error only).
- quickRunAllProductionRunTasks. Def SD:435. Impl PRS:3288. IN productionRunId. OUT none.
- quickStartAllProductionRunTasks. Def SD:440. Impl PRS:3324. IN productionRunId. OUT none.
- checkDecomposeInventoryItem. Def SD:391. Impl PRS:3500. IN inventoryItemId (optional in def, but a null id returns the InventoryItem-not-found error, PRS:3508-3512). OUT none.
- decomposeInventoryItem. Def SD:400. Impl PRS:3540. IN inventoryItemId (required), quantity (optional BigDecimal). OUT inventoryItemIds (List, ids of the new component items).
- createProductionRunsForProductBom. Def SD:117. Impl PRS:3191. IN productId, startDate (Timestamp), facilityId (all required); quantity (default 1, PRS:3205-3207), routingId, workEffortName, description. OUT productionRunId (the top-level run only), productionRuns (always an empty list, PRS:3224-3226; the def itself has a TODO, SD:127).
- createProductionRunsForOrder. Def SD:130. Impl PRS:3053. IN orderId (required); optional orderItemSeqId, shipGroupSeqId, quantity, fromDate (a String, not a Timestamp), shipmentId. OUT productionRuns (List of production run ids).
- Called by these (not in scope but needed): changeProductionRunTaskStatus SD:188 / PRS:820 (IN productionRunId, workEffortId=task id, statusId, issueAllComponents; OUT oldStatusId, newStatusId). changeProductionRunStatus SD:181 / PRS:605. productionRunTaskProduce SD:363 / PRS:2204. issueProductionRunTask SD:251 / GRV:63 (auth=false). issueInventoryItemToWorkEffort SD:320 / GRV:680 (auth=false; IN workEffortId, inventoryItem as GenericValue, quantity; OUT quantityIssued, finishedProductId).

## 2. Call order
A. Make a run from a BOM tree (no order)
1. createProductionRunsForProductBom: productId, startDate, facilityId, quantity, optional routingId. Returns productionRunId of the top node. Child runs for manufactured sub-assemblies are created first and linked.
Then to finish it (the run is PRUN_CREATED):
2. quickChangeProductionRunStatus (PRS:3372): productionRunId, statusId=PRUN_DOC_PRINTED. This is the step that lets tasks start (see 4.3).
3. quickStartAllProductionRunTasks: productionRunId. Tasks go to PRUN_RUNNING, header to PRUN_RUNNING. No components are issued (PRS:3350 sets issueAllComponents FALSE).
4. quickRunAllProductionRunTasks: productionRunId. Each task goes to PRUN_COMPLETED with components issued (PRS:3256 sets issueAllComponents TRUE). Header goes to PRUN_COMPLETED when the last task completes (PRS:1005-1010).
5. productionRunProduce (workEffortId=run id) puts the finished product in stock, then changeProductionRunStatus PRUN_CLOSED. quickChangeProductionRunStatus with statusId=PRUN_CLOSED does steps 2, 4, 5 and the close in one call (PRS:3385-3431).

B. Make runs for a sales order
1. createProductionRunsForOrder: orderId only, or orderId + orderItemSeqId (+ shipGroupSeqId, quantity). Facility is not a parameter: it comes from the order's ProductStore.inventoryFacilityId (BT:337-345), else the Shipment.originFacilityId when shipmentId is passed (BT:348-351).
2. Steps 2-5 of flow A on each id in productionRuns.

C. Disassemble a marketing package (MARKETING_PKG_AUTO)
1. decomposeInventoryItem: inventoryItemId, optional quantity. Or let checkDecomposeInventoryItem decide: inventoryItemId only.
No other step is needed. The service is self-contained (task, issue, produce all inside, PRS:3559-3660).

Triggers for checkDecomposeInventoryItem (all call it with inventoryItemId only):
- ECA on createShipmentReceipt commit, when returnId is set (product/servicedef/secas_shipment.xml:151-153) and when inventoryItemId is set (secas_shipment.xml:160-162). Both run in the caller's user context, no run-as-user on this action.
- cancelOrderInventoryReservation paths in product/minilang/product/inventory/InventoryReserveServices.xml:660-662 and :697-699.

## 3. Rows written
createProductionRunsForProductBom / ForOrder (through BT:332 -> BN:553 -> createProductionRun)
- BN:616 calls createProductionRun (PRS:185). It writes:
  - WorkEffort header: workEffortTypeId PROD_ORDER_HEADER, workEffortPurposeTypeId WEPT_PRODUCTION_RUN, currentStatusId PRUN_CREATED, facilityId, estimatedStartDate=startDate, quantityToProduce (PRS:272-281, via createWorkEffort).
  - WorkEffortGoodStandard on the header: workEffortGoodStdTypeId PRUN_PROD_DELIV, statusId WEGS_CREATED, estimatedQuantity, fromDate=startDate (PRS:297-305).
  - One WorkEffort task per active routing task: workEffortTypeId PROD_ORDER_TASK, currentStatusId PRUN_CREATED, workEffortParentId=run id, priority=sequenceNum, facilityId (PRS:330-344).
  - WorkEffortAssoc task to routing task: WORK_EFF_TEMPLATE (PRS:366).
  - WorkEffortGoodStandard per BOM component: PRUNT_PROD_NEEDED, WEGS_CREATED, estimatedQuantity=node quantity (PRS:398-404). It goes on the first task, or on the task named by the BOM line's routingWorkEffortId (PRS:390-391).
- Only for orderId plus orderItemSeqId on the top node: WorkOrderItemFulfillment(workEffortId, orderId, orderItemSeqId, shipGroupSeqId) (BN:629).
- For each manufactured child node: WorkEffortAssoc workEffortAssocTypeId WORK_EFF_PRECEDENCY, workEffortIdFrom=child run, workEffortIdTo=parent run, fromDate=startDate (BN:633-634).
- A shipmentId with no workEffortName gives workEffortName "SP_<shipmentId>_<productId>" (BN:603-604).

quickStartAllProductionRunTasks
- Per task in PRUN_CREATED, PRUN_SCHEDULED or PRUN_DOC_PRINTED (PRS:3343-3346): WorkEffort task currentStatusId=PRUN_RUNNING, actualStartDate=now (PRS:891-892 via updateWorkEffort). If header is not yet PRUN_RUNNING, header goes to PRUN_RUNNING (PRS:903-912).

quickRunProductionRunTask / quickRunAllProductionRunTasks
- Loops changeProductionRunTaskStatus without statusId, so each pass moves one step: CREATED/SCHEDULED/DOC_PRINTED to RUNNING, then RUNNING to COMPLETED (PRS:3253-3270).
- RUNNING to COMPLETED (PRS:925-1000): only when issueAllComponents is true (quickRun sets it) and the task has no WorkEffortInventoryAssign rows, issueProductionRunTask runs (PRS:929-940). For each PRUNT_PROD_NEEDED WorkEffortGoodStandard it writes WorkEffortInventoryAssign (assignInventoryToWorkEffort) and InventoryItemDetail with quantityOnHandDiff = minus the issued quantity and availableToPromiseDiff = minus the part not already reserved to this task, so 0 when the task held the reservation (GRV:570-596; reservation-first, then pool by reserveOrderEnumId default INVRO_FIFO_REC, GRV:216). It then updates the task: currentStatusId PRUN_COMPLETED, actualCompletionDate, quantityProduced raised to quantityToProduce minus quantityRejected (PRS:949-985), actualSetupMillis and actualMilliSeconds defaulted from estimates (PRS:975-985). It then calls createProductionRunTaskCosts (PRS:996).
- When every other task is already COMPLETED: header changeProductionRunStatus PRUN_COMPLETED (PRS:1005-1010), then getProductionRunCost and overhead costs (PRS:1019-1084).

decomposeInventoryItem (PRS:3540)
1. createWorkEffort: workEffortTypeId TASK, workEffortPurposeTypeId WEPT_PRODUCTION_RUN, currentStatusId CAL_COMPLETED, workEffortName "Decomposing product [..] inventory item [..]", facilityId = the item's facility, estimatedStartDate=now (PRS:3559-3571). No parent run.
2. issueInventoryItemToWorkEffort (PRS:3580, GRV:680). Non-serialized: WorkEffortInventoryAssign plus InventoryItemDetail with ATP and QOH diff = -quantityIssued, quantityIssued = min(quantity, ATP) (GRV:697-719). Serialized with a statusId: item statusId becomes INV_DELIVERED, quantity 1, assign row only (GRV:685-695).
3. getProductCost EST_STD for the package and each component (PRS:3598, 3638), costCoefficient = item unitCost / package standard cost, scale 10; 1.0 if standard cost is 0/null or item unitCost is null (PRS:3604-3613).
4. getManufacturingComponents (PRS:3621), then per component productionRunTaskProduce (PRS:3653): productId, quantity, facilityId, unitCost = coefficient x component standard cost, workEffortId = the TASK above. It writes InventoryItem (NON_SERIAL_INV_ITEM default, PRS:2224-2225), InventoryItemDetail +qty with workEffortId (PRS:2319-2322), WorkEffortInventoryProduced (PRS:2330), then balanceInventoryItems as user "system" (PRS:2341-2344).
- OUT inventoryItemIds = all new items (PRS:3658).

checkDecomposeInventoryItem writes nothing itself. It only calls decomposeInventoryItem (PRS:3525) with inventoryItemId and userLogin. No quantity is passed, so the whole item's ATP is issued.

## 4. Preconditions and failure modes
4.1 Run creation (createProductionRun, PRS:185)
- Product must exist: ManufacturingProductNotExist (PRS:208-211).
- A routing must exist for the product (getProductRouting): ManufacturingProductRoutingNotExist (PRS:232); routing needs at least one active task: ManufacturingRoutingHasNoRoutingTask (PRS:235).
- Caller needs MANUFACTURING_CREATE (SD:85, services_calendar.xml:65-71; check at framework/common/src/main/groovy/org/apache/ofbiz/common/permission/CommonPermissionServices.groovy:48; _ADMIN also passes).
- Product with no BOM children gives no run (BN:558 isManufactured; the top node passes ignoreSupplierProducts=true, BT:353-354, so only a child node with an active 10_MAIN_SUPPL SupplierProduct gets no run of its own, BN:565-566, 716-725): createProductionRunsForProductBom returns ManufacturingProductionRunIsNotRequiredForProductId (PRS:3219-3222).
- A failure in createProductionRun inside BN is only logged (BN:617-620). The top-level call then sees productionRunId null. createProductionRunsForProductBom returns the "not required" error above, so the real cause (missing routing, no permission) is hidden. createProductionRunsForOrder returns success with null added to productionRuns (PRS:3180).

4.2 createProductionRunsForOrder
- Order item not found: OrderErrorOrderItemNotFound (PRS:3089, 3104). With orderItemSeqId it reads OrderItem, or OrderItemShipGroupAssoc when shipGroupSeqId is also given (PRS:3076-3086).
- Items without productId or quantity are skipped (PRS:3127-3141).
- Items that already have a non-cancelled run (WorkAndOrderItemFulfillment, currentStatusId not PRUN_CANCELLED) are skipped with a warning only (PRS:3164-3168).
- fromDate String must be Timestamp.valueOf format "yyyy-mm-dd hh:mm:ss"; a bad value is swallowed and "now" is used (PRS:3066-3074).
- Facility comes from the order's ProductStore.inventoryFacilityId or the shipment's originFacilityId (BT:337-351). If both are empty, createProductionRun falls back to the product's own Product.facilityId (BN:585-593); with none, createProductionRun fails on required facilityId and the failure is only logged (BN:617-620).

4.3 Quick start and quick run
- Header must not be PRUN_CREATED when a task starts: ManufacturingProductionRunTaskCannotStartDocsNotPrinted (PRS:885). A freshly created run therefore fails quickStartAll and quickRunAll. Move it to PRUN_DOC_PRINTED (or SCHEDULED) with changeProductionRunStatus/quickChangeProductionRunStatus first.
- Earlier tasks (by routing order) must be COMPLETED or RUNNING: ManufacturingProductionRunTaskCannotStartPrevTasksNotCompleted (PRS:882).
- Run does not exist: ManufacturingProductionRunNotExists (PRS:3299, 3335). Task not in the run: ManufacturingProductionRunTaskNotExists (PRS:860).
- quickRunProductionRunTask does no null check on the task: a wrong taskId throws NullPointerException at PRS:3251 (not an error map).
- Same status returned twice: ManufacturingProductionRunUnableToProgressTaskStatus (PRS:3262-3268), for example a cancelled task.
- Component issue uses failIfItemsAreNotAvailable and failIfItemsAreNotOnHand defaults 'Y' (GRV:65-66). Stock of every PRUNT_PROD_NEEDED product must be at the run's facility (workEffort.facilityId) with ATP and QOH at least the needed quantity, or the whole task fails before any issue (GRV:75-139, ManufacturingMaterialsNotAvailable). changeProductionRunTaskStatus replaces that message with ManufacturingProductionRunStatusNotChanged (PRS:941-945), so the real reason is only in the log.
- Completing the last task needs the facility owner's PartyAcctgPreference, else ManufacturingProductionRunUnableToFindCosts (PRS:1020-1031).
- An issue failure on a policy-restricted facility: Facility.allowInventoryReallocation = N blocks failIfItemsAreNotAvailable=N (GRV:184-187) and caps issue to free ATP (GRV:541).
- The PRS:1012 check tests result, not serviceResult. A failure of changeProductionRunStatus to PRUN_COMPLETED is not detected there.

4.4 Decompose
- checkDecompose: item missing gives ProductInventoryItemNotFound (PRS:3509-3511). If item ATP total is null-safe and <= 0 it returns success without decomposing (PRS:3513). Product missing: ProductProductNotFound (PRS:3517). Acts only if the ProductType is MARKETING_PKG_AUTO or a child of it (PRS:3521-3522, EntityTypeUtil.hasParentType includes the type itself, framework/entity/src/main/java/org/apache/ofbiz/entity/util/EntityTypeUtil.java:124). Seed type: datamodel/data/seed/ProductSeedData.xml:309.
- decompose: item missing gives ManufacturingProductionRunCannotDecomposingInventoryItem (PRS:3553-3556). Issued quantity 0 (no ATP, or a serialized item with no statusId) gives ...NoMarketingPackagesFound (PRS:3585-3590). The TASK work effort from PRS:3559 was already created by then; the caller's transaction decides whether it survives.
- No components for the product gives ...NoComponentsFound (PRS:3625-3629). Components come from getManufacturingComponents on the MANUF_COMPONENT BOM.
- Component standard cost null throws NullPointerException at PRS:3645 (costCoefficient.multiply(null)).
- productionRunTaskProduce needs a currency: createInventoryItem takes currencyUomId from the facility owner's PartyAcctgPreference when empty, then from general.properties currency.uom.id.default (USD in trunk), and errors with FacilityInventoryItemsMissingCurrencyId only if both are empty (product/src/main/groovy/org/apache/ofbiz/product/product/inventory/InventoryServicesScript.groovy:143-156). Decompose does not pass currencyUomId to productionRunTaskProduce, so a trunk install gets USD.

4.5 Permissions on the chain (the quick/decompose services check none themselves; the services they call do, as the passed userLogin)
- createProductionRun: MANUFACTURING_CREATE (SD:85).
- createWorkEffort CREATE (workeffort/servicedef/services.xml:41-44), updateWorkEffort UPDATE (:85-88), createWorkEffortGoodStandard CREATE (:604-609), assignInventoryToWorkEffort UPDATE (:684-687): all workEffortGenericPermission, which tests WORKEFFORTMGR_<action>, then WORKEFFORTMGR_ROLE_<action> plus a work-effort role (workeffort/minilang/permission/WorkEffortPermissionServices.xml:28-60).
- createInventoryItem CREATE: facilityGenericPermission = CATALOG_CREATE or FACILITY_CREATE (product/servicedef/services_facility.xml:43-46; InventoryServicesScript.groovy:41-45).
- balanceInventoryItems: ORDERMGR_UPDATE (services_facility.xml:402-405; InventoryServicesScript.groovy:74-78). productionRunTaskProduce runs it as userLogin "system" (PRS:2341-2343), so the "system" UserLogin must exist.
- Seed: MANUFACTURING_VIEW/CREATE/UPDATE/DELETE/ADMIN permissions exist; only SUPER gets MANUFACTURING_ADMIN (manufacturing/data/ManufacturingSecurityPermissionSeedData.xml:23-30). Other groups, such as test group MANUFADMIN, get explicit rows (manufacturing/testdef/data/ManufacturingTestsData.xml:22-34: MANUFACTURING_*, WORKEFFORTMGR_CREATE and _UPDATE, ACCTG_ATX_*, ACCTG_PREF_VIEW, ACCOUNTING_CREATE and _UPDATE, FACILITY_CREATE). MANUFADMIN has FACILITY_CREATE, which satisfies createInventoryItem, but no CATALOG_ or ORDERMGR_ permission.
- Controller requests quickRunProductionRunTask, quickRunAllProductionRunTasks, quickStartAllProductionRunTasks, createProductionRunsForProductBom use security auth only (manufacturing/webapp/manufacturing/WEB-INF/controller.xml:745-762, 487-492): no permission gate in the service layer.

## 5. How trunk tests call these
All in TST (JUnit Jupiter, @JunitJupiterTest, PRS-based services run through dispatcher.runSync).
- quickStartAllProductionRunTasks: TST:270, in testProductionRunQuickIssueAndProduce (TST:244). Setup: userLogin TestManufAdmin (ManufacturingTestsData.xml:35-38), productId PROD_MANUF, facilityId WebStoreWarehouse, quantity 2.0, startDate now+1 day, createProductionRun, then quickChangeProductionRunStatus to PRUN_DOC_PRINTED (TST:267-269), then quickStartAll, then productionRunDeclareAndProduce.
- quickRunAllProductionRunTasks, indirectly: testQuickRunProductionRun (TST:375-413). createProductionRun, quickChangeProductionRunStatus DOC_PRINTED then PRUN_COMPLETED. Asserts header and task currentStatusId == PRUN_COMPLETED (TST:408-409) and getProductionRunCost totalCost non-zero.
- quickRunProductionRunTask: no direct test.
- createProductionRunsForOrder: TST:480 in testCreateProductionRunForOrder (TST:460-529), userLogin admin. Setup: createTestSalesOrderSingle(productId PROD_MANUF) gives orderId, then createProductionRunsForOrder with only orderId + userLogin. Asserts: productionRuns[0] set, header PROD_ORDER_HEADER, facilityId WebStoreWarehouse (from the product store), PRUN_CREATED, quantityToProduce 1.0, WorkEffortGoodStandard PRUN_PROD_DELIV, WorkOrderItemFulfillment row for the order (TST:482-512). Then DOC_PRINTED and CLOSED through quickChangeProductionRunStatus, and the order reservation moves to the produced item.
- Data: Product PROD_MANUF, BOM MAT_A_COST x2 and MAT_B_COST x3, routing ROUTING_COST (datamodel/data/demo/AccountingDemoData.xml:1588, 1607-1608, 1612). Test order of the tests matters: the file warns the order test must run before the quick tests, since their produced stock pre-satisfies the reservation (TST:455-459).
- Not tested in trunk: createProductionRunsForProductBom, checkDecomposeInventoryItem, decomposeInventoryItem, quickRunProductionRunTask by itself. Behavior for these is read from code only.

## 6. Pitfalls
1. Calling quickStartAll or quickRunAll on a run still in PRUN_CREATED fails (PRS:885). Do changeProductionRunStatus / quickChangeProductionRunStatus to PRUN_DOC_PRINTED first, as TST:267-269 and TST:396-398 do.
2. quickRunAll does not put finished goods in stock. Only the PRUN_CLOSED path of quickChangeProductionRunStatus calls productionRunProduce (PRS:3415-3431). TST:240-300 and 417-451 show produce and close.
3. quickStartAll issues no components; quickRun issues all of them (PRS:3350 vs 3256). Issue only happens when the task has no WorkEffortInventoryAssign rows (PRS:930-940). A task with any prior assign is completed without issuing the rest.
4. createProductionRunsForOrder has no facilityId and no startDate parameter. Facility comes from ProductStore.inventoryFacilityId (BT:343); fromDate is a String. A caller passing facilityId is ignored by the service (the input is not read). Use createProductionRunsForProductBom when you need an explicit facility (SD:117-126).
5. createProductionRunsForProductBom: productionRunId is only the top node's run, productionRuns is always empty (PRS:3224-3226). To find child runs, read WorkEffortAssoc WORK_EFF_PRECEDENCY with workEffortIdTo = the returned id (BN:633-634).
6. createProductionRunsForOrder returns success even when nothing was created: a duplicate item is skipped (PRS:3164-3168), and a failed createProductionRun adds null to the list (PRS:3180, BN:617-620). Check that every id is non-null and that WorkOrderItemFulfillment rows exist (TST:506-511).
7. Quantity passed to createProductionRunsForOrder is written onto the loaded OrderItem (or OrderItemShipGroupAssoc) in memory only when orderItemSeqId is passed (PRS:3093), and the loop then reads that same object's quantity (PRS:3138-3139), so it sets the run quantity for that one item. Without orderItemSeqId the parameter is ignored and each run quantity is its order item quantity.
8. quickRunProductionRunTask with a bad taskId throws NullPointerException (PRS:3251). Validate the task id first, with WorkEffort.workEffortParentId = productionRunId.
9. Material shortage is reported as ManufacturingProductionRunStatusNotChanged (PRS:941-945). Read the log line "issueProductionRunTask - Pre-check Fail" (GRV:131) for the product and shortfall. Stock must be at the run's facility (GRV:93-101).
10. decomposeInventoryItem quantity is capped at the item's ATP and the item must be NON_SERIAL_INV_ITEM or a SERIALIZED_INV_ITEM with a statusId (GRV:685-719). quantity above ATP is silently reduced, not an error (GRV:700).
11. checkDecomposeInventoryItem does not accept quantity and does nothing for non-MARKETING_PKG_AUTO products, or when ATP <= 0 (PRS:3513-3522). Call decomposeInventoryItem directly for a partial quantity.
12. Decompose cost: component unitCost = (item unitCost / package EST_STD cost) x component EST_STD cost (PRS:3604-3645). Seed standard costs for every component or PRS:3645 throws. Currency needs no setup: createInventoryItem falls back to USD (InventoryServicesScript.groovy:143-156).
13. The decompose TASK work effort has no parent run and is already CAL_COMPLETED (PRS:3559-3561). Do not look for it under a production run; find it by name "Decomposing product [..]" or through WorkEffortInventoryAssign / WorkEffortInventoryProduced on the inventory items.
14. A user with MANUFACTURING_* only cannot run decompose or quickRun end to end: the chain also needs WORKEFFORTMGR_*, and createInventoryItem needs CATALOG_CREATE or FACILITY_CREATE (4.5). The ECA path on createShipmentReceipt (secas_shipment.xml:153,162) runs as the receiving user, so the receiver needs these too.
15. PRS:1012 checks the wrong variable (result, not serviceResult) after changeProductionRunStatus to COMPLETED. Re-read the header status after quickRunAll rather than trust the success result.
