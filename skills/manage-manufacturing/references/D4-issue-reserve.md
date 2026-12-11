# D4 Issuing and reserving production run components

Trunk: the trunk checkout @ 9a8596393f. All paths are relative to it.
Abbreviations: SD = applications/manufacturing/servicedef/services_production_run.xml
PRS = applications/manufacturing/src/main/groovy/org/apache/ofbiz/manufacturing/jobshopmgt/ProductionRunServicesScript.groovy
PRR = same folder, ProductionRunResServices.groovy
TST = applications/manufacturing/src/test/groovy/org/apache/ofbiz/manufacturing/test/InventoryIssuanceTests.groovy
RSV = applications/product/minilang/product/inventory/InventoryReserveServices.xml
Entity names in trunk: `WorkEffortInvRes` (not "WorkEffortInventoryRes") and `WorkEffortInventoryAssign`.
Both are keyed on the TASK (type PROD_ORDER_TASK), never the run header (type PROD_ORDER_HEADER, PRR:82-83 / Java ProductionRunServices.java:273).

## 1. Services
All engine=groovy unless noted. "Def" = servicedef line, "Impl" = method line.

issueProductionRunTask. Def SD:251 (auth=false). Impl PRS:63.
- IN: workEffortId (required). Optional: reserveOrderEnumId, failIfItemsAreNotAvailable (default Y, PRS:65), failIfItemsAreNotOnHand (default Y, PRS:66).
- OUT: none declared. Returns success message only (PRS:168).
- Loops WorkEffortGoodStandard rows of the task: statusId WEGS_CREATED, type PRUNT_PROD_NEEDED, filterByDate (PRS:68-73). Calls issueProductionRunTaskComponent with quantity = estimatedQuantity - already issued (PRS:152).
- No-op success when the task is missing or PRUN_CANCELLED (PRS:67, 168).

issueProductionRunTaskComponent. Def SD:262 (auth=false). Impl PRS:175.
- IN required: workEffortId, productId. Optional: fromDate, quantity, failIfItemsAreNotAvailable, failIfItemsAreNotOnHand, reserveOrderEnumId, lotId, inventoryItemId, locationSeqId, secondaryLocationSeqId, reasonEnumId, description (SD:276-288).
- OUT: none. Returns success() even when it skipped (PRS:476-481).
- secondaryLocationSeqId is declared but no Groovy reads it (grep: 0 hits in the jobshopmgt Groovy files).

issueInventoryItemToWorkEffort. Def SD:320. Impl PRS:680.
- IN: workEffortId, inventoryItem (a GenericValue, SD:327, so local dispatcher only), quantity optional.
- OUT: quantityIssued, finishedProductId (PRS:720).
- Caller in trunk: decomposeInventoryItem, ProductionRunServices.java:3580.

executeProductionRunTaskComponentAtomic. Def SD:291. Impl PRS:726. Issues from one given inventoryItemId, no sweep. IN required: workEffortId, productId; inventoryItemId is optional in the definition (SD:291-305) but the code returns an error when no item is found for it (PRS:727-731). Needs inventoryItemId in practice.

reserveWorkEffortInventory. Def SD:484. Impl PRR:149. Low-level writer of WorkEffortInvRes.
- IN: workEffortId, inventoryItemId, quantity (all required). Optional: productId, reserveOrderEnumId, quantityNotAvailable, reservedDatetime, promisedDatetime, sequenceId.
- Adds to an existing row (PRR:172-186) or creates one (PRR:188). Fails on item/product mismatch (PRR:162-169).

reserveWorkEffortInventoryItem. Def SD:497. Impl PRR:213. The manufacturing entry point for one component.
- IN required: workEffortId, productId, facilityId, quantity. Optional: inventoryItemId, quantityNotAvailable, requireInventory (default N, PRR:263), reserveOrderEnumId (default INVRO_FIFO_REC, PRR:214), lotId.
- OUT: none declared (SD:497-508). The code returns quantityNotReserved (direct path 0.0, PRR:258; generic path RSV:347), but the dispatcher drops undeclared OUT fields (ServiceDispatcher.java:529).
- With inventoryItemId: direct path PRR:219-258. Without: calls reserveProductInventoryByFacility (SD in applications/product/servicedef/services_facility.xml:548) at PRR:264.

autoReserveWorkEffortInventory. Def SD:510. Impl PRR:65.
- IN: productionRunId or workEffortId (the RUN header id; PRR:66), reserveOrderEnumId optional. Auto-reserves the whole run.
- Reads child tasks (PROD_ORDER_TASK, PRR:82-84) and their PRUNT_PROD_NEEDED rows (PRR:90-93). For each: qtyNeeded = estimatedQuantity - reserved - issued (PRR:123); calls reserveWorkEffortInventoryItem (PRR:129).
- Idempotent: skips when qtyNeeded <= 0 (PRR:124).

releaseProductionRunTaskComponent. Def SD:536. Impl PRR:321. IN: workEffortId, inventoryItemId, productId; quantity, appendInventoryItemDetail (default true) optional.
getTaskQuantities (SD:545, PRR:430): issued, reserved, netReserved, shortfall, remaining for one task+product.
createWorkEffortInvRes / updateWorkEffortInvRes / deleteWorkEffortInvRes: entity-auto, SD:559, 563, 567. PK = workEffortId + inventoryItemId + productId (applications/datamodel/entitydef/workeffort-entitymodel.xml:611-613).
reconcileGlobalReservations (SD:307, PRS:856): rebalances after an issue. Used by setUpInventory (TST:1114-1115).
reallocateAndIssueInventory (SD:572, PRR:722) and getProductionRunTaskForceIssueImpact (SD:525, PRR:462): the move-then-issue flow for facilities that allow reallocation.

Product-component services these call:
- assignInventoryToWorkEffort. Def applications/workeffort/servicedef/services.xml:684 (permission-service workEffortGenericPermission UPDATE, :687). Impl applications/workeffort/minilang/workeffort/WorkEffortSimpleServices.xml:185.
- createInventoryItemDetail. Def applications/product/servicedef/services_facility.xml:113. Impl applications/product/minilang/product/inventory/InventoryServices.xml:115.
- balanceInventoryItems. Def services_facility.xml:402 (permission orderInventoryPermissionCheck UPDATE, :405).

## 2. Call order for the business flow
Setup (data first): Facility with autoReservePrun, allowInventoryReallocation, reconcilePrunBackorders (applications/datamodel/entitydef/product-entitymodel.xml:1015-1017); NON_SERIAL_INV_ITEM rows with ATP/QOH; BOM ProductAssoc MANUF_COMPONENT (II_PROD_MANUF in testdef data :45-46; the chain products in TST:1051-1054).
1. createProductionRun {productId, pRQuantity, startDate, facilityId, userLogin} (SD:82). Returns productionRunId. Creates the task(s) and one PRUNT_PROD_NEEDED row per BOM component, statusId WEGS_CREATED, estimatedQuantity from BOM (ProductionRunServices.java:397-403). Also one PRUN_PROD_DELIV row on the header (Java:298-302).
2. changeProductionRunStatus {productionRunId, statusId: PRUN_DOC_PRINTED} (SD:181; TST:1204-1210). Only allowed from PRUN_CREATED or PRUN_SCHEDULED. Moves run and tasks to PRUN_DOC_PRINTED (Java:667-701).
3. SECA fires on return of step 2 (applications/manufacturing/servicedef/secas.xml:43-47): condition checkProductionRunFacilityAutoReserve (Facility.autoReservePrun = Y, PRR:273-296), then autoReserveWorkEffortInventory {productionRunId}. Skip step 3 by hand-calling reserveWorkEffortInventoryItem on a facility with autoReservePrun=N (TST:1216-1222, 836-847).
4. Optional manual reserve: reserveWorkEffortInventoryItem {workEffortId: taskId, productId, facilityId, quantity, inventoryItemId?} (TST:841-845).
5. Issue the whole task: issueProductionRunTask {workEffortId: taskId, failIfItemsAreNotAvailable?, failIfItemsAreNotOnHand?, reserveOrderEnumId?, userLogin} (TST:93-96).
6. Or issue one component: issueProductionRunTaskComponent {workEffortId: taskId, productId, quantity?, inventoryItemId? | lotId? | locationSeqId?, failIfItem...?} (TST:643-646).
7. Task status change with issueAllComponents=true also calls issueProductionRunTask at PRUN_RUNNING to PRUN_COMPLETED when the task has no WorkEffortInventoryAssign yet (Java:929-939).
8. updateProductionRunTask (Java:2424) issues the proportional rest via issueProductionRunTaskComponent (Java:2535) when issueRequiredComponents is set, the task is PRUN_RUNNING and quantity produced is added (Java:2480, 2495).
Always pass a real userLogin: assignInventoryToWorkEffort checks permission (services.xml:687). Tests use userLogin `system` (TST:39).

## 3. Rows written
Reserve, item given (PRR:219-258):
- WorkEffortInvRes {workEffortId, inventoryItemId, productId, quantity, quantityNotAvailable, reserveOrderEnumId, reservedDatetime...} via createWorkEffortInvRes or updateWorkEffortInvRes (PRR:172-188). physical = min(max(qty - requestedQna, 0), max(ATP, 0)); quantityNotAvailable = max(qty - physical, requestedQna) (PRR:237-238).
- InventoryItemDetail {inventoryItemId, workEffortId, availableToPromiseDiff = -physical, quantityOnHandDiff = 0} only if physical > 0 (PRR:246-252).
Reserve, no item (generic path, RSV:23):
- Non-physical product: nothing written (RSV:43-45).
- In stock: InventoryItemDetail {availableToPromiseDiff = -deduct, workEffortId} (RSV:530-537) and WorkEffortInvRes via reserveWorkEffortInventory (RSV:560-571). Order: FLT_PICKLOC items (RSV:88-109), then FLT_BULK (RSV:111-134), then items with no location (RSV:136-165).
- Shortfall with requireInventory=N: WorkEffortInvRes with quantity == quantityNotAvailable on the last non-serial item (RSV:238-248) or on a new NON_SERIAL_INV_ITEM made by user `system` (RSV:253-337). No InventoryItemDetail is written for a work effort here (guard `if-empty workEffortId`, RSV:196-198, 281-283). The backorder is only the Res row.
Issue, non-serial (PRS:503-672), per inventory item:
- WorkEffortInventoryAssign {workEffortId, inventoryItemId, quantity}: created, or quantity added to the existing row (WorkEffortSimpleServices.xml:188-201). statusId is not set by issue calls. quantity is floating-point (workeffort-entitymodel.xml:630).
- InventoryItemDetail {workEffortId, availableToPromiseDiff = -max(deduct - ownPhysicalRes, 0), quantityOnHandDiff = -deduct, reasonEnumId, description} (PRS:585-593).
- Own WorkEffortInvRes reduced (updateWorkEffortInvRes) or removed (deleteWorkEffortInvRes) (PRS:600-621).
- Other tasks' Res rows on the same item may be demoted: quantityNotAvailable += deduct plus an ATP-restoring InventoryItemDetail (PRS:1030-1058). Only when failIfItemsAreNotAvailable != Y and facility allowInventoryReallocation = Y (PRS:998).
- balanceInventoryItems on the item as user `system` (PRS:663-667).
- Accounting SECA on assignInventoryToWorkEffort (applications/accounting/servicedef/secas_ledger.xml:53-55) runs createAcctgTransForWorkEffortIssuance (GeneralLedgerServices.xml:1620). When PartyAcctgPreference.enableAccounting is not N it writes AcctgTrans entries D WIP_INVENTORY / C RAWMAT_INVENTORY (GL account types, resolved through GlAccountTypeDefault) and a second InventoryItemDetail with accountingQuantityDiff = -quantity (GeneralLedgerServices.xml:1661-1690). That is why tests assert accounting total == QOH (TST:1178-1179).
Issue, serialized: item statusId INV_AVAILABLE -> INV_DELIVERED, assign qty 1 (PRS:491-502). Release of a serialized reservation sets it back to INV_AVAILABLE (PRR:370-374).
Issue, last resort (both fail flags N, shortfall left): assignInventoryToWorkEffort plus InventoryItemDetail with ATP and QOH diff = -shortfall on the last non-serial item, or a new NON_SERIAL_INV_ITEM (PRS:408-459). QOH goes negative (covered by TST:1009-1020: S6_12 ends with ATP -20; TST:657-675 uses inventoryItemId, so it takes the override path, not this one).
Completion: WorkEffortGoodStandard.statusId = WEGS_COMPLETED when estimatedQuantity <= total issued (PRS:463-475).
InventoryItemDetail create triggers entity ECA updateInventoryItemFromDetail, which rewrites the item totals (applications/product/entitydef/eecas.xml:66-68; InventoryServices.xml:141-149). Never write InventoryItem totals directly.

## 4. Preconditions and failure modes
- Task WorkEffort must exist: else error "Cannot find the production run task..." (PRS:177-179).
- Parent run must exist and not be PRUN_CANCELLED or PRUN_CLOSED: else label ManufacturingAddProdCompInCompCanStatusError (PRS:189-194). Only the task's parent is read; the task status is not checked.
- Task needs a PRUNT_PROD_NEEDED row for the product. Without it the service logs and returns success with nothing issued (PRS:476-481).
- Task.facilityId must be set: the pool query uses it (PRS:311). createProductionRun sets it from facilityId.
- Policy gate: failIfItemsAreNotAvailable = 'N' passed explicitly on a facility with allowInventoryReallocation = 'N' returns error "Inventory Policy forbids inventory reallocation for this facility" (PRS:184-187). Tested: TST:403-421. The default 'Y' set later at PRS:217 does not trigger it.
- Strict shortfall: failIfItemsAreNotAvailable=Y and need > free ATP + own reservations, or failIfItemsAreNotOnHand=Y and need > QOH. Error label ManufacturingMaterialsNotAvailable (ManufacturingUiLabels.xml:2905) from PRS:129-139 (task-wide pre-check) or PRS:355-365 / 409-419 (per component). fail() throws ServiceErrorException (GroovyBaseScript.groovy:210); GroovyEngine turns it into an error result (GroovyEngine.java:122-129).
- Per-item guard in a traditional facility: "Inventory Policy forbids inventory reallocation: Item [..] has insufficient capacity" (PRS:538-561).
- issueProductionRunTask's pre-check runs when EITHER flag is Y (PRS:76). Both default to Y, so a plain call is strict.
- Manual override (lotId, locationSeqId or inventoryItemId given): "No inventory item found for the selected Lot/Location." (PRS:795-797); "Insufficient physical inventory in selected Lot/Location." (PRS:812-815); "...already promised to other tasks." or "Manual issuance blocked..." (PRS:824-830). Override returns its own result and skips pool issue (PRS:226-229).
- Reserve: item belongs to another product: "Product Identity Mismatch" (PRR:164-169, 221-226).
- assignInventoryToWorkEffort: inventoryItemId and workEffortId required (services.xml:690-700), permission workEffortGenericPermission UPDATE.
- balanceInventoryItems needs ORDERMGR_UPDATE, so trunk runs it as user `system` (PRS:663-667). A `system` UserLogin must exist.
- reserveProductInventoryByFacility with requireInventory=Y and no stock: error ProductCannotReserveInventoryNotEnoughStock (RSV:173-180).
- Errors inside `run service:` and runService() throw (GroovyBaseScript.groovy:49-55, 65-66), so the later `ServiceUtil.isError(...)` checks after those calls in PRS never see an error map. Inline helper results are different: see Pitfall 7.
- Transaction: an error return poisons the caller's transaction. Tests call failing services with runSync(name, ctx, 0, true) (TST:70-72).

## 5. How trunk tests call it
Suite: applications/manufacturing/testdef/InventoryIssuanceTests.xml:23-33 (data load, then two Jupiter classes). Registered in applications/manufacturing/ofbiz-component.xml:47. Data: applications/manufacturing/testdef/data/InventoryIssuanceTestData.xml (company II_COMPANY, PartyAcctgPreference enableAccounting=Y :51-54, GlAccount and GlAccountTypeDefault rows :59-72, facilities :28-32 with the three policy flags, BOM :44-49).
Helpers (same file, class InventoryIssuanceTestSupport, TST:1023): setUpInventory (TST:1073) creates NON_SERIAL_INV_ITEM with zero totals, adds one InventoryItemDetail with ATP/QOH/accounting diff, then runs reconcileGlobalReservations. setUpProductionRun (TST:1196) = createProductionRun + changeProductionRunStatus PRUN_DOC_PRINTED, returns the FIRST TASK id (tasks[0]). assertInventoryIntegrity (TST:1125) checks Assign sum, Res sum minus quantityNotAvailable, ATP, accounting == QOH, WEGS_COMPLETED.
Cases (class InventoryIssuanceTests TST:35; PolicyMatrix TST:812):
- Strict failure: 100 A in stock, need 120, issueProductionRunTask default flags -> error. TST:60-73.
- Force with reallocation: failIfItemsAreNotAvailable=N on WH with allowInventoryReallocation=Y; affected task's Res demoted to quantityNotAvailable=50. TST:78-108.
- Backorder then stock arrives, then issue with N. TST:209-235. Receipt triggers SECA reassign on balanceInventoryItems (secas.xml:49-52; TST:114-148).
- Policy gate: WH_TRADITIONAL + N -> error text 'forbids inventory reallocation'. TST:403-421.
- Manual lot issue: reserveWorkEffortInventoryItem then issueProductionRunTaskComponent {lotId, quantity: 5.0, failIfItemsAreNotAvailable: N}. TST:624-650.
- Forced negative: failIfItemsAreNotAvailable=N and failIfItemsAreNotOnHand=N, QOH -10, with inventoryItemId given (override path, PRS:226-229). TST:657-675. The last-resort path is TST:1009-1020.
- No auto-reserve facility matrix, S6 cases: manual reserve then issue, no reserve then issue, insufficient stock with Y/N flags. TST:836-1020. E.g. S6_9: reserve 20 on empty item, issue with both N -> issued 20, ATP -20 (TST:968-990).
- Release: TST:349-396 (appendInventoryItemDetail true adds one detail row, false adds none).

## 6. Pitfalls
1. Pass the TASK id, not the run id, to issue and reserve services. Components hang on tasks (PRS:68-71, PRR:82-93). autoReserveWorkEffortInventory is the one that takes the run id (PRR:66). Proof: setUpProductionRun returns tasks[0] (TST:1213).
2. Omitting quantity on issueProductionRunTaskComponent issues the full estimatedQuantity again, not the remainder (PRS:212). issueProductionRunTask computes the remainder (PRS:152). A second blind call double-issues.
3. Cost-order enum mismatch. Issue code and sort helper switch on INVRO_COST_DESC/INVRO_COST_ASC (PRS:287-291, PRR:34-37), but seed enums are INVRO_GUNIT_COST/INVRO_LUNIT_COST (applications/datamodel/data/seed/ProductSeedData.xml:363-364) and the product reserve minilang uses those (RSV:57-59). A seeded cost enum falls to the FIFO-received default (PRS:305-307).
4. Reserved-for-others stock is not free: pool pre-check counts ATP > 0 plus the task's own Res only (PRS:333-348). To take stock reserved by another task you need failIfItemsAreNotAvailable=N and facility allowInventoryReallocation=Y, nothing else works (PRS:372, 538-548).
5. Do not create a backorder by writing InventoryItemDetail yourself for work efforts. Trunk's reserve path deliberately skips the detail for workEffortId (RSV:196-198) and records the debt as Res.quantityNotAvailable. Use reserveWorkEffortInventoryItem (requireInventory defaults N, PRR:263).
6. Never write WorkEffortInvRes with a bare entity create. PK includes productId and the Res row must come with the matching ATP detail (PRR:246-252). Use reserveWorkEffortInventory/Item. Release with releaseProductionRunTaskComponent: it deletes or reduces the row and restores ATP; pass appendInventoryItemDetail=false when stock was already issued, or ATP leaks (PRR:376-394; TST:376-396).
7. Inline helper errors can be swallowed. issueProductionRunTaskComponentInline is a plain method call. In the pool loop `return inlineResult` inside `.each` (PRS:395-398) only leaves the closure, so the loop continues. The reservation-first loop ignores the result completely (PRS:265). Do not rely on its error to abort.
8. issueInventoryItemToWorkEffort is not reservation-aware. Non-serial: issues min(quantity, ATP) and silently issues 0 when ATP <= 0 (PRS:698-700, 720). It deletes no Res row. Serialized: any non-empty statusId qualifies (PRS:685). Check OUT quantityIssued (Java:3581-3589 does).
9. Service description for lotId is wrong: it says failIfItemsAreNotAvailable is forced to Y (SD:274). Code only defaults to Y (PRS:217); an explicit N with a lot passes (TST:624-650). With a lot/location/item the override path runs and ignores the reservation-first sweep (PRS:226-229).
10. `inventoryItemId: null` Res lookups (PRS:519-522, 633-637; TST:1164) cannot match: inventoryItemId is a PK field (workeffort-entitymodel.xml:612). Backorders always sit on a real item. Query by workEffortId+productId and read quantityNotAvailable instead.
11. getProductionRunTaskForceIssueImpact blocks unless allowInventoryReallocation = 'Y'. Anything other than 'Y' (including null) sets policyViolation (PRR:497-504). reallocateAndIssueInventory enforces 'N' only (PRR:766-773). TST:764-783 tests the null case.
12. WorkEffortInventoryAssign.quantity is a Double summed in minilang (WorkEffortSimpleServices.xml:190-194). Compare with a scale (tests use setScale(2), TST:1120). Do not assert exact equality.
13. The auto-reserve SECA fires only on changeProductionRunStatus to PRUN_DOC_PRINTED AND facility.autoReservePrun = Y (secas.xml:43-47). A run created and started without that status has no reservations; issue then goes straight to pool stock.
14. Accounting runs inside assignInventoryToWorkEffort via SECA (secas_ledger.xml:53). Only enableAccounting = N gives a warning and no entries (GeneralLedgerServices.xml:1645-1653). A missing PartyAcctgPreference leaves enableAccounting empty, so entries are still written (getPartyAccountingPreferences returns an empty value, AcctgAdminServices.groovy:50-73). With accounting on, GL account types WIP_INVENTORY and RAWMAT_INVENTORY must map to GL accounts through GlAccountTypeDefault (test data :69-72).
15. testdef and Jupiter class source: all three test classes live in one file (TST:34, 812, 1023). Only the suite XML names the first two. Do not split without updating testdef/InventoryIssuanceTests.xml:28,32.
