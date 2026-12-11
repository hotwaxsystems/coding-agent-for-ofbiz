# D5 Declaring and producing goods (trunk 9a8596393f)

Paths. PRS = applications/manufacturing/src/main/java/org/apache/ofbiz/manufacturing/jobshopmgt/ProductionRunServices.java.
SD = applications/manufacturing/servicedef/services_production_run.xml. PT = applications/manufacturing/src/test/groovy/org/apache/ofbiz/manufacturing/test/ProductionRunTests.groovy.
IIT = same dir, InventoryIssuanceTests.groovy. The five Manufacturing services below are engine java, auth=true, no permission-service (SD:332-392, 411-428). createWorkEffortInventoryProduced (workeffort) is entity-auto, auth=true.

## 1. Services

updateProductionRunTask (the "declare" step: quantityProduced / quantityRejected). Def SD:411; impl PRS:2424-2599.
- IN required: productionRunId, productionRunTaskId. Optional: addQuantityProduced, addQuantityRejected, addSetupTime, addTaskTime, partyId, comments, issueRequiredComponents (Boolean, default false PRS:2447-2448), componentsLocationMap (Map). fromDate/thruDate declared, never read. No OUT.
- Quantities are deltas, added to the task's stored totals (PRS:2484-2492, 2587-2588).

productionRunProduce. Def SD:332; impl PRS:1819-2130. timeout 7200.
- IN required: workEffortId (the production run HEADER id). Optional: quantity (INOUT, default = declared-minus-produced), quantityUomId, inventoryItemTypeId (default NON_SERIAL_INV_ITEM PRS:1838), lotId, locationSeqId, createLotIfNeeded (default TRUE PRS:1843), autoCreateLot (default FALSE).
- OUT: inventoryItemIds (List), quantity.

productionRunDeclareAndProduce. Def SD:347; impl PRS:2132-2201. timeout 7200.
- IN required: workEffortId (header), quantity (INOUT, required). Optional: quantityUomId, inventoryItemTypeId, locationSeqId, lotId, createLotIfNeeded, autoCreateLot, componentsLocationMap. OUT: inventoryItemIds, quantity (from produce, PRS:2193-2201).
- Web caller: ProductionRunEvents.java:45-110 (controller.xml:787-789).

productionRunTaskProduce. Def SD:363; impl PRS:2204-2353. No timeout override.
- IN required: workEffortId (TASK id), productId, quantity. Optional: facilityId, locationSeqId (declared SD:370, never read), unitCost, currencyUomId, inventoryItemTypeId, lotId, isReturned (default "N"). OUT: inventoryItemIds.
- quantityUomId is read (PRS:2217) but NOT declared in SD:363-378, so it is always null.

productionRunTaskReturnMaterial. Def SD:380; impl PRS:2356-2425.
- IN required: workEffortId (TASK id), productId. Optional: quantity (null or 0 returns success and does nothing PRS:2368-2370), inventoryItemTypeId, lotId. quantityUomId read PRS:2366, not declared. No OUT.

createWorkEffortInventoryProduced (called by all produce paths). Def applications/workeffort/servicedef/services.xml:1510; entity-auto create; IN workEffortId, inventoryItemId both required.

## 2. Call order (business flow)

Prereq data: product with BOM/routing, facility with ownerPartyId, PartyAcctgPreference for that owner, createProductionRun done (see D1-D4 refs).
1. createProductionRun {productId, pRQuantity, startDate, facilityId, userLogin} -> productionRunId; header and tasks PRUN_CREATED (PT:50-63).
2. changeProductionRunStatus {productionRunId, statusId=PRUN_DOC_PRINTED} (PT:132; quickChangeProductionRunStatus does the same, PT:267). Required before start: header must not be PRUN_CREATED (PRS:884-887).
3. Start tasks: quickStartAllProductionRunTasks {productionRunId} (PT:270) or changeProductionRunTaskStatus {productionRunId, workEffortId=taskId, statusId=PRUN_RUNNING} (IIT:173-176). Header flips to PRUN_RUNNING (PRS:903-917).
4a. One call: productionRunDeclareAndProduce {workEffortId=headerId, quantity, lotId?, inventoryItemTypeId?, componentsLocationMap?} (PT:287-295). It declares on every RUNNING task, issues materials, then produces.
4b. Or stepwise: updateProductionRunTask {productionRunId, productionRunTaskId, addQuantityProduced, addQuantityRejected?, issueRequiredComponents=true} per task, then productionRunProduce {workEffortId=headerId, quantity?, lotId?}.
4c. Or complete tasks without declaring: changeProductionRunTaskStatus statusId=PRUN_COMPLETED auto-fills task quantityProduced = quantityToProduce - (produced+rejected) (PRS:960-970); then productionRunProduce {workEffortId=headerId, quantity} (IIT:186-193).
5. Close: quickChangeProductionRunStatus statusId=PRUN_CLOSED runs quickRunAll, productionRunProduce (no quantity, produces the remainder), then changeProductionRunStatus CLOSED (PRS:3406-3430; PT:439-452 asserts only the CLOSED statuses; PT:520-529 shows the produced item exists after CLOSED).
6. Return unused material: productionRunTaskReturnMaterial {workEffortId=taskId, productId, quantity, lotId?}.
7. productionRunTaskProduce is not a normal caller entry; it is used by returns (PRS:2410) and decomposeInventoryItem (PRS:3653).

## 3. Rows written

updateProductionRunTask:
- If issueRequiredComponents and addQuantityProduced>0 and task quantityToProduce>0 (PRS:2495-2500): per WorkEffortGoodStandard of the task (PRS:2502), required = estimatedQuantity * (producedSoFar+add) / task.quantityToProduce minus WorkEffortAndInventoryAssign already issued (PRS:2504-2517); if >0 calls issueProductionRunTaskComponent {workEffortId, productId, fromDate, quantity, locationSeqId, secondaryLocationSeqId, failIfItemsAreNotAvailable} (PRS:2520-2537). Rows come from that service (D4 ref).
- addTaskTime>0: createTimeEntry {rateTypeId=FLC, hours=addTaskTime/3600000} (PRS:2549-2556).
- WorkEffort (task) updated through updateWorkEffort: quantityProduced = old+add, quantityRejected = old+add, actualMilliSeconds, actualSetupMillis (PRS:2565-2593). No inventory rows.

productionRunProduce (non-serialized, PRS:2052-2114):
- Lot: if lot not found and createLotIfNeeded -> createLot {creationDate=now} with lotId from context (PRS:1893-1900). lotId null still creates a Lot with a sequence id (see pitfall 2).
- ProductFacility (productId, facilityId) created if missing (PRS:1971-1984).
- InventoryItem via createInventoryItem (PRS:2067): productId, inventoryItemTypeId=NON_SERIAL_INV_ITEM, facilityId=header.facilityId, datetimeReceived, datetimeManufactured=now, comments "Created by production run <id>", lotId, locationSeqId, uomId, unitCost only if nonzero (PRS:2059-2066). No statusId is set for NON_SERIAL. ownerPartyId and currencyUomId default inside createInventoryItem (InventoryServicesScript.groovy:136-156 in applications/product).
- InventoryItemDetail via createInventoryItemDetail (PRS:2079): inventoryItemId, workEffortId=header, availableToPromiseDiff = quantityOnHandDiff = quantity; accountingQuantityDiff defaults 0 (applications/product/minilang/product/inventory/InventoryServices.xml:135-137).
- WorkEffortInventoryProduced (PRS:2087): workEffortId=header id, inventoryItemId. Entity PK is both fields (applications/datamodel/entitydef/workeffort-entitymodel.xml:643-656).
- balanceInventoryItems run as userLogin "system", with priorityOrderId/priorityOrderItemSeqId when header has a WorkOrderItemFulfillment (PRS:2093-2105).
- Header WorkEffort via updateWorkEffort: quantityProduced = old+quantity, actualCompletionDate=now (PRS:2113-2119). Header currentStatusId is not changed.
- SERIALIZED branch (PRS:1991-2050): quantity.intValue() items, each statusId INV_AVAILABLE, detail diffs 1, one WorkEffortInventoryProduced and one balanceInventoryItems per item.

productionRunTaskProduce: same four rows, but workEffortId is the TASK id in both the detail and WorkEffortInventoryProduced (PRS:2264-2272, 2322-2330); facilityId defaults to header facility of the task id (PRS:2228-2231); unitCost/currencyUomId only passed when unitCost non-null (PRS:2246-2248); comment "Created by production run task <id>"; does not touch quantityProduced of any WorkEffort.

productionRunTaskReturnMaterial: one productionRunTaskProduce call with isReturned="Y", currencyUomId=uomId (null), quantity, lotId (PRS:2410-2413). Result: a new InventoryItem of productId with detail +quantity, linked to the task by WorkEffortInventoryProduced.

## 4. Preconditions and failure modes

updateProductionRunTask:
- Run not found: ManufacturingProductionRunNotExists (PRS:2462). Task id not a child: ManufacturingProductionRunTaskNotExists (PRS:2475).
- Task currentStatusId must be PRUN_RUNNING else ManufacturingProductionRunTaskNotRunning (PRS:2480-2482).
- updateWorkEffort needs workEffortGenericPermission UPDATE (workeffort services.xml:85).
productionRunProduce, in order:
- No PROD_ORDER_TASK child: ManufacturingProductionRunTaskNotExists (PRS:1856). Product produced has productTypeId WIP: ManufacturingProductIsWIP (PRS:1859).
- maxQuantity = LAST task quantityProduced (by priority, ProductionRun.java:391-402) minus header quantityProduced. maxQuantity <= 0 returns SUCCESS with empty inventoryItemIds, no rows (PRS:1874-1876).
- quantity > maxQuantity: ManufacturingProductionRunProductProducedNotStillAvailable (PRS:1883-1885).
- Lot passed but missing and createLotIfNeeded=false: ManufacturingLotNotExists (PRS:1903-1905).
- Facility owner without PartyAcctgPreference: ManufacturingProductionRunUnableToFindCosts (PRS:1927-1935). The run needs header facilityId.
- Product.lotIdFilledIn Mandatory without lotId, or Forbidden with lotId: error from createInventoryItem (InventoryServicesScript.groovy:112-117).
- No header status check exists. Produce works in any header status as long as the last task has declared quantity.
productionRunDeclareAndProduce:
- header.quantityProduced + quantity > header.quantityToProduce: ManufacturingQuantityProducedIsHigherThanQuantityDeclared (PRS:2157-2159).
- Only tasks with currentStatusId PRUN_RUNNING are declared (PRS:2165); other tasks are skipped silently. Declaration per task = (header produced + quantity) minus task declared (PRS:2156, 2171-2176).
- issueRequiredComponents is forced TRUE (PRS:2175); a failure in issueProductionRunTaskComponent (not enough stock, failIfItemsAreNotAvailable default Y) returns the error.
productionRunTaskProduce: no status checks; missing facilityId with a bad task id throws via ProductionRun (PRS:2228-2231). Inventory item creation errors (negative unit cost, missing facility) bubble from createInventoryItem.
productionRunTaskReturnMaterial: quantity > issued minus already-returned: ManufacturingProductionRunTaskCannotReturnMoreItems (PRS:2372-2400). Issued = sum WorkEffortAndInventoryAssign.quantity for task+product; returned = first InventoryItemDetail.quantityOnHandDiff of each WorkEffortAndInventoryProduced row. The "task must be running" check is a TODO, not enforced (PRS:2407).
Status graph for the header and tasks: StatusValidChange PRUN_CREATED/SCHEDULED/DOC_PRINTED -> RUNNING -> COMPLETED -> CLOSED (applications/datamodel/data/seed/WorkEffortSeedData.xml:168-177); updateWorkEffort rejects other jumps (WorkEffortServicesScript.groovy:239-243).

## 5. How trunk tests call it

- PT:243-371 testProductionRunQuickIssueAndProduce: user TestManufAdmin (group MANUFADMIN, testdef/data/ManufacturingTestsData.xml:35-38); product PROD_MANUF, facility WebStoreWarehouse (ProductDemoData.xml:80; PROD_MANUF in AccountingDemoData.xml:1588, ProductFacility at 1602); pRQuantity 2; DOC_PRINTED via quickChange (PT:267), quickStartAllProductionRunTasks (PT:270), productionRunDeclareAndProduce {quantity 1.0, lotId LOT12345, inventoryItemTypeId NON_SERIAL_INV_ITEM} (PT:287-295). Asserts: header+task PRUN_RUNNING (PT:303-304), WorkEffortAndInventoryProduced quantityOnHandTotal sum 1.0 (PT:306-325), materials consumed 2.0 / 3.0, header.quantityProduced 1.0. Second call (PT:329) then quickChange to PRUN_COMPLETED; asserts produced 2.0, materials 4.0 / 6.0, header COMPLETED (PT:340-363), AcctgTrans exists (PT:369).
- PT:374-415 testQuickRunProductionRun, PT:417-452 testQuickCloseProductionRun: quickChange to COMPLETED/CLOSED without calling produce directly.
- PT:460-531 testCreateProductionRunForOrder: after quickChange CLOSED, the produced item (WorkEffortAndInventoryProduced) receives the order reservation (PT:520-529).
- IIT:186-193 testS4_2_ProductionChainAutoSatisfaction (IIT:152): productionRunProduce {workEffortId=headerId, quantity 15.0} after changeProductionRunTaskStatus to PRUN_COMPLETED; reads inventoryItemIds[0]. Setup helper setUpProductionRun IIT:1196-1214 (createProductionRun then changeProductionRunStatus PRUN_DOC_PRINTED, returns first task id, user "system"); facility via storeFacility with ownerPartyId II_COMPANY (IIT:156-157).
- Suite files: testdef/productionruntests.xml:24-30 loads the data then runs the class. No trunk test calls productionRunTaskProduce, productionRunTaskReturnMaterial or updateProductionRunTask directly.

## 6. Pitfalls

1. Header id vs task id. productionRunProduce and productionRunDeclareAndProduce take the HEADER id; productionRunTaskProduce and productionRunTaskReturnMaterial take the TASK id; WorkEffortInventoryProduced rows land on the id you pass (PRS:2030/2087 header vs 2272/2330 task). Query produced stock for a run with the header id (PT:306, IIT:191).
2. Lot is created even when you pass no lotId. createLotIfNeeded defaults TRUE and Lot lookup with a null id finds nothing, so createLot generates a sequence-id Lot (PRS:1843, 1893-1900). Pass createLotIfNeeded=false to avoid this; pass lotId to name it (PT:251, 291).
3. Produce with nothing declared is a silent success. If the last task quantityProduced is not above header quantityProduced, the service returns success with empty inventoryItemIds (PRS:1874-1876). Check inventoryItemIds.
4. Declaration is on tasks, produce is capped by the LAST task. Declare on a task before it is COMPLETED; declare-and-produce skips tasks not PRUN_RUNNING (PRS:2165). A completed task is auto-filled to quantityToProduce (PRS:960-970), which can make produce yield more than you declared.
5. Header status is not checked or changed by produce; closing is a separate step, and CLOSED itself calls produce (PRS:3415-3430). Calling produce then close does not double-produce because maxQuantity is 0 on the second call (PRS:1874).
6. Task must be PRUN_RUNNING to declare (PRS:2480) and header must be past PRUN_CREATED to start the task (PRS:884-887). Printing the doc is a hard prerequisite for any run (PT:267-270).
7. componentsLocationMap key. Real callers key it by the component's WorkEffortGoodStandard GenericPK {workEffortId, productId, fromDate, workEffortGoodStdTypeId=PRUNT_PROD_NEEDED} (ProductionRunEvents.java:75-84; lookup PRS:2518-2523). PT:278-285 keys by a productId String, which never matches, so its locations are ignored.
8. quantityUomId on productionRunTaskProduce and ReturnMaterial is silently dropped (not in SD:363-390). ReturnMaterial also passes uomId as currencyUomId (PRS:2412), which is always null; set unit cost via productionRunTaskProduce directly if you need it. locationSeqId on productionRunTaskProduce is ignored (PRS:2204-2353).
9. Return material needs prior issuance: returning more than issued-minus-returned fails (PRS:2398). "Returned" is measured by each produced item's first InventoryItemDetail (PRS:2385-2393); do not add details before the return is read.
10. isReturned=Y skips auto-creation of the Lot (InventoryServicesScript.groovy:118-127); a lotId that is not already a Lot will break the InventoryItem foreign key INV_ITEM_LOT (product-entitymodel.xml:2010). Not run by trunk tests; unverified.
11. Non-serialized items get no statusId; serialized get INV_AVAILABLE (PRS:1998 vs 2055). Serialized quantity is truncated with intValue() (PRS:1993).
12. Inside a single outer transaction (tests), produce calls balanceInventoryItems as user "system"; that UserLogin must exist (PRS:2096-2100).
13. Header quantityProduced and actualCompletionDate are set by produce, task quantityProduced by declare/complete. Reading header quantityProduced before produce shows 0 even if tasks are declared (PT:326 asserts it after produce).
