# D3 Production run create and status lifecycle (trunk 9a8596393f)

Path keys (all under the trunk applications folder):
- SD = manufacturing/servicedef/services_production_run.xml
- P = manufacturing/src/main/java/org/apache/ofbiz/manufacturing/jobshopmgt/ProductionRunServices.java
- PR = same dir, ProductionRun.java
- TDS = manufacturing/src/main/java/org/apache/ofbiz/manufacturing/techdata/TechDataServices.java
- SEED = datamodel/data/seed/WorkEffortSeedData.xml
- T = manufacturing/src/test/groovy/org/apache/ofbiz/manufacturing/test/ProductionRunTests.groovy
- WES = workeffort/src/main/groovy/org/apache/ofbiz/workeffort/workeffort/workeffort/WorkEffortServicesScript.groovy

## 1. Services
All engine=java, auth=true, location org.apache.ofbiz.manufacturing.jobshopmgt.ProductionRunServices.

createProductionRun: SD:82-95, impl P:185-443.
- IN required: productId, pRQuantity (BigDecimal), startDate (Timestamp), facilityId (SD:86-89).
- IN optional: routingId, workEffortName, description (SD:90-92).
- OUT: productionRunId, estimatedCompletionDate (SD:93-94; set P:438-439).
- Only run service with a permission-service: manufacturingPermissionService CREATE (SD:85). Its permission is MANUFACTURING (services_calendar.xml:65-70), so caller needs MANUFACTURING_CREATE (seed: ManufacturingSecurityPermissionSeedData.xml:24).

updateProductionRun: SD:171-180, impl P:537-603.
- IN required: productionRunId. IN optional: quantity, estimatedStartDate, workEffortName, description, facilityId. No OUT. No permission-service.

changeProductionRunStatus: SD:181-187, impl P:605-818.
- IN required: productionRunId. IN optional: statusId. OUT: newStatusId (required). No permission-service.

changeProductionRunTaskStatus: SD:188-197, impl P:820-1098.
- IN required: productionRunId, workEffortId (the task id). IN optional: statusId, issueAllComponents (Boolean, default FALSE P:826-828).
- OUT: oldStatusId, newStatusId (both required).

quickChangeProductionRunStatus: SD:445-450, impl P:3372-3446.
- IN required: productionRunId, statusId. No OUT. Helpers: quickStartAllProductionRunTasks SD:440-444 impl P:3324; quickRunAllProductionRunTasks SD:435-439 impl P:3288; quickRunProductionRunTask SD:429-434 impl P:3237 (IN productionRunId, taskId).

cancelProductionRun: SD:451-455, impl P:82-167.
- IN required: productionRunId. No OUT.

Calendar helpers (not services): TDS:179 getTechDataCalendar, TDS:370 addForward, PR:421 getEstimatedTaskTime. Calendar CRUD services: services_calendar.xml:27-62 (entity-auto).

SECA (manufacturing/servicedef/secas.xml:43-47): on return of changeProductionRunStatus, if newStatusId == PRUN_DOC_PRINTED and Facility.autoReservePrun == Y (ProductionRunResServices.groovy:273-297; field defined product-entitymodel.xml:1015) then sync autoReserveWorkEffortInventory (SD:510).
Requirement SECAs call createProductionRunFromRequirement (secas.xml:23-33), not covered here.

## 2. Call order (business flow)
1. createProductionRun {productId, pRQuantity, startDate, facilityId, [routingId]} -> productionRunId. Header and tasks are PRUN_CREATED (P:276, P:336).
2. (optional) updateProductionRun {productionRunId, quantity | estimatedStartDate | facilityId ...} while header is PRUN_CREATED or PRUN_SCHEDULED (P:548).
3. (optional) changeProductionRunStatus {productionRunId, statusId=PRUN_SCHEDULED}, from PRUN_CREATED only (P:629). Header and all tasks go to SCHEDULED.
4. changeProductionRunStatus {productionRunId, statusId=PRUN_DOC_PRINTED} (or omit statusId) from CREATED or SCHEDULED (P:668-704). Header and all tasks go to DOC_PRINTED. SECA may reserve stock.
5. changeProductionRunTaskStatus {productionRunId, workEffortId=task, statusId=PRUN_RUNNING} per task in priority order (P:876-921). First start moves header to RUNNING (P:903-914).
6. (stock moves, other topics: productionRunDeclareAndProduce / issueProductionRunTask / productionRunProduce).
7. changeProductionRunTaskStatus {..., statusId=PRUN_COMPLETED, [issueAllComponents=true]} per task (P:927-1092). Completing the last task moves header to COMPLETED (P:1005-1012).
8. productionRunProduce {workEffortId=productionRunId} then changeProductionRunStatus {statusId=PRUN_CLOSED} from COMPLETED (P:777-812). quickChange does both (P:3415-3431).
9. Cancel instead of 3-8: cancelProductionRun {productionRunId} while header is CREATED/SCHEDULED (P:98).
Shortcut: quickChangeProductionRunStatus {productionRunId, statusId} walks the chain (P:3385-3436); see section 6 pitfall 7.

Status chain (SEED:160-166): PRUN_CREATED 01, PRUN_SCHEDULED 02, PRUN_DOC_PRINTED 03 (label "Confirmed"), PRUN_RUNNING 04, PRUN_COMPLETED 05, PRUN_CLOSED 06, PRUN_CANCELLED 10; statusTypeId PRODUCTION_RUN.
Valid changes (SEED:168-177): CREATED->{DOC_PRINTED, SCHEDULED, RUNNING, CANCELLED}; SCHEDULED->{DOC_PRINTED, RUNNING, CANCELLED}; DOC_PRINTED->RUNNING; RUNNING->COMPLETED; COMPLETED->CLOSED. There is no DOC_PRINTED->CANCELLED row.
Tasks use the same statuses and the same StatusValidChange rows.

## 3. Rows written
createProductionRun, in order:
- WorkEffort header via createWorkEffort (P:272-283): workEffortTypeId=PROD_ORDER_HEADER, workEffortPurposeTypeId=WEPT_PRODUCTION_RUN, currentStatusId=PRUN_CREATED, workEffortName, description, facilityId, estimatedStartDate=startDate, quantityToProduce=pRQuantity. Default name = productName(or productId)-routingName(or routingId) (P:263-269). workEffortId from sequence (WES:207).
- WorkEffortStatus row for PRUN_CREATED via createWorkEffortStatus (WES:222-225).
- WorkEffortGoodStandard for the product (P:297-312): workEffortId=run, productId, workEffortGoodStdTypeId=PRUN_PROD_DELIV, statusId=WEGS_CREATED, estimatedQuantity=pRQuantity, fromDate=startDate.
- Per routing task assoc that is active at startDate (P:318):
  - WorkEffort task via createWorkEffort (P:333-352): workEffortTypeId=PROD_ORDER_TASK, workEffortPurposeTypeId=WEPT_PRODUCTION_RUN, currentStatusId=PRUN_CREATED, workEffortParentId=run, priority=assoc.sequenceNum, name/description/fixedAssetId/reservPersons/estimatedSetupMillis/estimatedMilliSeconds copied from the routing task, facilityId, quantityToProduce=pRQuantity, estimatedStartDate, estimatedCompletionDate.
  - WorkEffortAssoc WORK_EFF_TEMPLATE routingTask -> run task (P:362-375).
  - WorkEffortPartyAssignment copies (P:378, impl P:446-482) and WorkEffortCostCalc copies (P:379, impl P:484-522).
  - WorkEffortGoodStandard per BOM node (P:384-413): workEffortId=task, productId=node product, workEffortGoodStdTypeId=PRUNT_PROD_NEEDED, statusId=WEGS_CREATED, fromDate=ProductAssoc.fromDate, estimatedQuantity=node.getQuantity(). Included when ProductAssoc.routingWorkEffortId is null and this is the first task, or equals this routing task id (P:389-391).
- Header update: estimatedCompletionDate = end of last task (P:424-435).

changeProductionRunStatus (each via updateWorkEffort, WES:234-259, which also writes WorkEffortStatus and bumps revisionNumber):
- ->SCHEDULED: header + every task currentStatusId (P:629-664).
- ->DOC_PRINTED: header + every task (P:668-704).
- ->RUNNING: header only, actualStartDate=now (P:709-748). Blocked if a WORK_EFF_PRECEDENCY predecessor run is not COMPLETED/RUNNING/CLOSED (P:711-727).
- ->COMPLETED: header only, actualCompletionDate=now (P:753-773).
- ->CLOSED: header and every task (P:777-812).
changeProductionRunTaskStatus:
- ->RUNNING: task currentStatusId, actualStartDate=now (P:890-901); header RUNNING via changeProductionRunStatus when not already RUNNING (P:903-914).
- ->COMPLETED: task currentStatusId, actualCompletionDate=now, quantityProduced raised to quantityToProduce when produced+rejected is less (P:950-969), actualSetupMillis defaults to estimated (P:971-973), actualMilliSeconds defaults to quantityProduced*estimatedMilliSeconds (P:974-980); then createProductionRunTaskCosts (P:996). Last task: header COMPLETED (P:1005-1012), then getProductionRunCost and CostComponent rows ACTUAL_* via createCostComponent (P:1023-1075).
updateProductionRun: header estimatedStartDate/estimatedCompletionDate/name/description (PR:140-143), facilityId (P:573-576, stored PR:151), header quantityToProduce and PRUN_PROD_DELIV estimatedQuantity (PR:145-150), every PRUNT_PROD_NEEDED estimatedQuantity rescaled by new/old (PR:208-221), every task estimatedStartDate/estimatedCompletionDate (PR:265-285, stored PR:152-156).
cancelProductionRun: header currentStatusId=PRUN_CANCELLED (P:111-118); PRUN_PROD_DELIV rows WEGS_CREATED->WEGS_CANCELLED (P:119-130); each task PRUN_CANCELLED (P:134-143); its PRUNT_PROD_NEEDED rows WEGS_CREATED->WEGS_CANCELLED (P:145-156).

## 4. Preconditions and failure modes
createProductionRun:
- Product missing: "ManufacturingProductNotExist" (P:209).
- Routing: getProductRouting (P:225; RoutingServicesScript.groovy:29-113) matches WorkEffortGoodStandard ROU_PROD_TEMPLATE for the product active at startDate; else falls back to WorkEffort DEFAULT_ROUTING (RoutingServicesScript.groovy:94-101; seed ManufacturingSeedData.xml:45-47). Null routing -> "Product Routing link doesn't exist" (P:235). No tasks -> "ManufacturingRoutingHasNoRoutingTask" (P:238).
- BOM: getManufacturingComponents (P:253); a product with no BOM yields an empty component list (BOMServices.java:392 drops root), and the run is still created without PRUNT_PROD_NEEDED rows.
- Calendar: tasks need a TechDataCalendar; fallback calendarId DEFAULT (TDS:206-213, seed ManufacturingSeedData.xml:40-41).
- facilityId is never checked in P:185-443; a bad id fails at WorkEffort create (FK).
- Caller needs MANUFACTURING_CREATE (SD:85) and, inside, workEffortGenericPermission for createWorkEffort (workeffort services.xml:44, :1314): WORKEFFORTMGR_CREATE. Test user has both (testdef/data/ManufacturingTestsData.xml:23,27).
updateProductionRun: missing/empty id -> "ManufacturingProductionRunNotUpdated" (P:598-602); header not CREATED/SCHEDULED -> "Production Run Printed" error (P:548-551). If dates changed and header is SCHEDULED, setEstimatedDeliveryDates runs (P:578-586).
changeProductionRunStatus: missing run -> ManufacturingProductionRunNotExists (P:617); statusId equal to current -> success no change (P:621-626); any unmatched pair returns success with newStatusId=current and no change (P:814-817). updateWorkEffort rejects pairs not in StatusValidChange (WES:239-243).
changeProductionRunTaskStatus: task not child of run -> ManufacturingProductionRunTaskNotExists (P:860); start with an earlier-priority task not RUNNING/COMPLETED -> "Cannot Start Prev Tasks Not Completed" (P:880-883); start while header is PRUN_CREATED -> "Cannot Start Docs Not Printed" (P:884-887).
cancelProductionRun: header not CREATED/DOC_PRINTED/SCHEDULED -> "Cannot cancel productionRun, not in a valid status" (P:98, P:166); a linked run (WORK_EFF_PRECEDENCY) not cancelled -> MandatoryProductionRunFound error (P:100-109; ProductionRunHelper.java:88-98).
Completing the last task needs a PartyAccountingPreference for facility.ownerPartyId, else "ManufacturingProductionRunUnableToFindCosts" (P:1023-1031).

## 5. Trunk tests (T), user TestManufAdmin, product PROD_MANUF, facility WebStoreWarehouse
- Setup data: demo AccountingDemoData.xml:1588-1623 (PROD_MANUF, MANUF_COMPONENT MAT_A_COST qty 2 and MAT_B_COST qty 3, routing ROUTING_COST, TASK_COST_CALC); user/groups testdef/data/ManufacturingTestsData.xml:22-38. Suite: testdef/productionruntests.xml:29; ofbiz-component.xml:46.
- T:33-95 createProductionRun {userLogin, productId, pRQuantity=5, startDate=now+1d, facilityId}: asserts header PROD_ORDER_HEADER/PRUN_CREATED/quantityToProduce 5, PRUN_PROD_DELIV 5, task fixedAssetId WORKCENTER_COST setup 600000 ms, task 300000 ms, WorkEffortCostCalc TASK_COST_CALC, PRUNT_PROD_NEEDED qty 10 and 15.
- T:97-143 changeProductionRunStatus SCHEDULED then DOC_PRINTED; header and task both follow.
- T:145-187 updateProductionRun {estimatedStartDate} after SCHEDULED; header and task estimatedStartDate equal the new date.
- T:189-240 quickChangeProductionRunStatus SCHEDULED then cancelProductionRun; header, task PRUN_CANCELLED, PRUN_PROD_DELIV and PRUNT_PROD_NEEDED rows WEGS_CANCELLED.
- T:243-370 quick DOC_PRINTED, quickStartAllProductionRunTasks, productionRunDeclareAndProduce, quick COMPLETED.
- T:374-413 quick DOC_PRINTED then quick COMPLETED; T:415-452 quick DOC_PRINTED then quick CLOSED (header and task PRUN_CLOSED).

## 6. Pitfalls
1. Param names differ: create uses pRQuantity (SD:87), update uses quantity (SD:175). Create takes startDate (SD:88), update takes estimatedStartDate (SD:176).
2. routingId not linked to the product silently falls back to DEFAULT_ROUTING: getProductRouting looks up ROU_PROD_TEMPLATE for that product only (RoutingServicesScript.groovy:38-47, 94-101). Verify the returned task names if you pass routingId.
3. Header DOC_PRINTED->CANCELLED is not a valid change (SEED:168-177) but cancelProductionRun lets DOC_PRINTED in (P:98). It fails inside updateWorkEffort (WES:242) and returns an error; cancel before confirming.
4. cancelProductionRun success text says PRUN_DOC_PRINTED (P:162-163); trust the rows, not the message. Same wrong text in P:747, P:772, P:921, P:1090, and the SCHEDULED branch says PRUN_CLOSED (P:663). Use OUT newStatusId.
5. Starting a task while the header is SCHEDULED is allowed (only CREATED blocked, P:884). The inner changeProductionRunStatus(RUNNING) then matches no branch (RUNNING needs DOC_PRINTED, P:709) and returns success with the header still SCHEDULED. Always confirm to DOC_PRINTED first.
6. Completing the last task: the error check after the header-complete call tests the wrong map (P:1012 isError(result), not serviceResult), so a header failure is swallowed. Re-read the header status after the last task.
7. quickChangeProductionRunStatus reads "startAllTasks" (P:3380) but SD:445-450 declares only productionRunId and statusId, so a service-call caller cannot pass it; call quickStartAllProductionRunTasks (SD:440) yourself, as T:270 does. Quick RUNNING starts tasks only when startAllTasks == Y (P:3397). Quick COMPLETED/CLOSED issues components with issueAllComponents=true (P:3253-3258 loop in quickRunProductionRunTask) and runs quickRunAllProductionRunTasks (P:3406-3410) and completes every task. Quick CLOSED also runs productionRunProduce first (P:3420).
8. PRUN_SCHEDULED is optional: DOC_PRINTED is reachable from CREATED (P:668, SEED:168). Tasks move to SCHEDULED/DOC_PRINTED only through the header call (P:640-660, P:685-700).
9. Each task estimatedStartDate chains from the previous task's end (P:420), the first task starts at startDate; the header estimatedStartDate is startDate (P:279). Task order is by priority = routing assoc sequenceNum (PR:372-377).
10. Estimated dates: totalTime = estimatedSetupMillis + estimatedMilliSeconds*qty (PR:435, default taskTime 1, setup 0), or the customMethod service when estimateCalcMethod is set (PR:437-458); end = addForward(calendar, start, totalTime) (P:326-327, TDS:370-389). Calendar = task.fixedAssetId's calendarId, else first child asset's calendar, else DEFAULT (TDS:179-215). Do not set estimatedCompletionDate yourself; update recomputes it when quantity or start date changes (PR:137-139, PR:289-292).
11. updateProductionRun does not change task quantityToProduce, only component estimatedQuantity (PR:208-221). A header facilityId change is not copied to tasks (P:573-576).
12. updateProductionRun, changeProductionRunStatus, changeProductionRunTaskStatus and cancelProductionRun have no permission-service (SD:171-197, 451-455); the inner updateWorkEffort still requires WORKEFFORTMGR_UPDATE (workeffort services.xml:88).
13. Cancel does not release inventory reservations or touch ProductionRun stock rows; it only sets statuses (P:111-156). Do not assume SECA cleanup.
14. Through the header, only RUNNING sets actualStartDate (P:734) and COMPLETED sets actualCompletionDate (P:759); CLOSED sets no actual date (P:781-783).
