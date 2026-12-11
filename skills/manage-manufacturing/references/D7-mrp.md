# D7-mrp: MRP and requirements (trunk 9a8596393f)

Paths: M = applications/manufacturing, O = applications/order, D = applications/datamodel.
Java = M/src/main/java/org/apache/ofbiz/manufacturing. MS = Java/mrp/MrpServices.java. PRS = Java/jobshopmgt/ProductionRunServices.java.
SD = M/servicedef/services_mrp.xml. All services below are auth="true" unless stated.

## 1. Services

executeMrp  engine=java  def SD:28-40  impl MS:1157-1511  timeout=7200, max-retry=0 (SD:29-30)
- Permission: manufacturingPermissionService CREATE (SD:32) = MANUFACTURING_CREATE or admin (M/servicedef/services_calendar.xml:65-70).
- IN, all optional: facilityId, facilityGroupId, mrpName, defaultYearsOffset (Integer), mrpRunLogId, jobTrackerId (SD:33-38).
- Must pass facilityId OR facilityGroupId, else error ManufacturingMrpFacilityNotAvailable (MS:1174-1179).
- OUT: msgResult List (SD:39), always returned as an empty list (MS:1496-1497). Real result is in MrpRunLog.
- Runs synchronously when called directly. Async entry is launchMrpRun.

launchMrpRun  engine=java  def SD:66-92  impl MS:794-932
- IN optional: facilityGroupId, facilityId, mrpName, defaultYearsOffset (SD:71-74). CREATE permission (SD:70).
- Same facility rule as executeMrp (MS:801-803).
- OUT: runId, mrpRunLogId (both = MrpRunLog id), jobId, mrpId (null at queue time), statusId, failureReason, failureMessage, runTime, durationMillis, startDateTime, finishDateTime, runAsUser (SD:75-91; filled MS:907-930).
- Used by REST POST /rest/api/mrp-planning/runs (M/api/mrp-planning.rest.xml:39-42) and controller runMrpGo (M/webapp/manufacturing/WEB-INF/controller.xml:469-474).

createMrpRunLogAndTrackerBeforeQueueingMrp  java  def SD:51-65  impl MS:695-779  require-new-transaction (SD:53)
- IN optional: mrpRunLogId (INOUT), jobTrackerId, mrpName, facilityId, facilityGroupId, defaultYearsOffset, runStatusId, startedAt.

createMrpRunLog / updateMrpRunLog  entity-auto on MrpRunLog  SD:41-50
- create: PK mrpRunLogId is INOUT and required (SD:43); nonpk optional IN. update: PK required (SD:48).

initMrpEvents  java  def SD:93-101  impl MS:76-529
- IN required: mrpId, facilityId, manufacturingFacilityId, reInitialize (Boolean). Optional: defaultYearsOffset (SD:96-100).
- reInitialize and manufacturingFacilityId are required by the definition but never read in the method body (grep in MS:76-529 finds neither). Pass any value (executeMrp passes TRUE and the plant id, MS:1248-1251).
- No permission-service, no OUT params. Returns success or error only (MS:525-528).

createMrpEvent  java  def SD:108-118  impl Java/mrp/InventoryEventPlannedServices.java:48-64  auth="false"
- IN required: mrpId, productId, eventDate (Timestamp), mrpEventTypeId, quantity (BigDecimal). Optional: facilityId, eventName.
- Create-or-add: same PK (mrpId, productId, eventDate, mrpEventTypeId) adds quantity and appends eventName with ", " (createOrUpdateMrpEvent, InventoryEventPlannedServices.java:66-92).

findProductMrpQoh  java  def SD:102-107 declares IN productId, OUT quantityOnHandTotal. The registered invoke="findProductMrpQoh" has signature (String mrpId, ..., Delegator) at MS:541-564, not (DispatchContext, Map). Do not call it as a service; call the static Java method (MS:546) or getInventoryAvailableByFacility.

Read services (groovy, SD:139-209): findMrpEventPlans (filters facilityId, facilityGroupId, mrpId, productId, mrpEventTypeId, attentionOnly, pageIndex, pageSize max 100), findMrpRuns (jobId, mrpId, statusId, fromDate, daysBack), findPlanningFacilities. Test-asserted limit: pageSize 1..100 (M/src/test/groovy/org/apache/ofbiz/manufacturing/api/MrpPlanningServicesTests.groovy:134-155).

createProductionRunFromRequirement  java  def M/servicedef/services_production_run.xml:141-147  impl PRS:2634-2704
- IN: requirementId (required), quantity (optional, default requirement.quantity, else 1; PRS:2660-2665). OUT: productionRunId.
- No permission-service on this service, but it calls createProductionRun which has CREATE permission (services_production_run.xml:85).

createProductionRun  java  services_production_run.xml:82-95  impl PRS:185+
- IN required: productId, pRQuantity, startDate, facilityId. Optional: routingId, workEffortName, description. OUT: productionRunId.

approveRequirement  java  def O/servicedef/services_requirement.xml:163-168  impl PRS:2600-2632
- IN: requirementId (required), quantity (optional, declared but never read; body uses only requirementId, PRS:2605-2624).
- Does one thing: runSync updateRequirement with statusId=REQ_APPROVED and the requirement's own requirementTypeId (PRS:2620-2624).

createRequirement  simple  O/servicedef/services_requirement.xml:37-48  impl O/minilang/requirement/RequirementServices.xml:23-38
- IN required: requirementTypeId. Optional nonpk Requirement fields via requirementInterface (services_requirement.xml:28-36). INOUT optional: requirementId (line 47; set by the method, RequirementServices.xml:25-37). Status defaults to REQ_CREATED when none is given (RequirementServices.xml:28-30). Permission ORDERMGR_CREATE (lines 40-42).
updateRequirement  entity-auto update  services_requirement.xml:49-54; OUT oldStatusId (line 53), filled by EntityAutoEngine (framework/service/src/main/java/org/apache/ofbiz/service/engine/EntityAutoEngine.java:412-431). The same engine rejects a status change not in StatusValidChange (EntityAutoEngine.java:451-465).

## 2. Call order for the business flow

1. Set up data once: Product.billOfMaterialLevel filled (service initLowLevelCode, M/servicedef/services_bom.xml:92). Job 8400 would run it daily (M/data/ManufacturingScheduledServices.xml:30) but that data file is commented out in M/ofbiz-component.xml:33, so it is not loaded: schedule the job or run the service by hand. Creating or deleting a MANUF_COMPONENT ProductAssoc updates the level by ECA (M/servicedef/secas.xml:34-40). ProductFacility rows (minimumStock, reorderQuantity, daysToShip) for each planned product at the warehouse. Routing for built products.
2. launchMrpRun {facilityId} (or {facilityGroupId}, plus optional mrpName, defaultYearsOffset, userLogin with MANUFACTURING_CREATE). Returns runId immediately; status is SERVICE_PENDING until the queued job starts (MS:721-722, 916), so a later read may show SERVICE_RUNNING.
   - Or call executeMrp {facilityId, mrpName?, defaultYearsOffset?, userLogin} for a synchronous run.
3. Inside executeMrp (MS:1157-1511), in order:
   a. startMrpRunLog: set MrpRunLog SERVICE_RUNNING, JobTracker JOB_T_RUNNING (MS:957-1028).
   b. Resolve facilities (MS:1180-1224).
   c. mrpId = getNextSeqId("MrpEvent") (MS:1240).
   d. runSync initMrpEvents {mrpId, facilityId, manufacturingFacilityId, reInitialize=TRUE, defaultYearsOffset} (MS:1248-1253).
   e. Loop BOM level 0,1,2,... over MrpEventView ordered productId, eventDate (MS:1266-1281); stop after 3 empty levels (MS:1493).
   f. Per product: write INITIAL_QOH event, explode BOM with getManufacturingComponents, walk events accumulating stock; below minimumStock on a demand event or the last event, build a ProposedOrder, createRequirement, write PROP_* event (MS:1304-1484).
   g. finishMrpRunLog: SERVICE_FINISHED or SERVICE_FAILED (MS:1100-1141, 1503).
4. Read results: findMrpRuns / findMrpEventPlans, or query MrpRunLog (by mrpRunLogId), Requirement (statusId=REQ_PROPOSED, description "MRP_<mrpName>"), MrpEvent (by mrpId).
5. Approve a proposal: approveRequirement {requirementId} or updateRequirement {requirementId, statusId=REQ_APPROVED, requirementTypeId} (the ECA below reads requirementTypeId from the call; without it no production run is made). Valid move REQ_PROPOSED to REQ_APPROVED/REQ_REJECTED (D/data/seed/OrderSeedData.xml:255-256).
6. INTERNAL_REQUIREMENT approved: ECA runs createProductionRunFromRequirement {requirementId} sync on commit (M/servicedef/secas.xml:23-28). PRODUCT_REQUIREMENT approved: nothing is built; it feeds the next MRP run as PROD_REQ_RECP (MS:226-255). Purchase flow beyond that is in the order component, outside this topic.
7. Manual production run, when the ECA did not fire: createProductionRunFromRequirement {requirementId, quantity?}.

## 3. Rows written

executeMrp and helpers
- MrpRunLog: create (id = mrpRunLogId arg, else jobTrackerId, else seq; MS:683-690) with runStatusId SERVICE_RUNNING, startedAt (MS:966-976), or SERVICE_PENDING when made by launchMrpRun (MS:721-722). At end update: runStatusId SERVICE_FINISHED / SERVICE_FAILED, finishedAt, durationMillis, mrpId (only if not empty; MS:1103-1126), failureReason SERVICE_ERROR / RUNTIME_EXCEPTION (MS:1032, 1036), failureMessage, mrpEventCount, proposedRequirementCount, outcomeMessage (MS:1117-1123). Entity: D/entitydef/manufacturing-entitymodel.xml:166-197.
- RuntimeData + JobTracker (jobTrackerId = mrpRunLogId, serviceName executeMrp, statusId JOB_T_SCHEDULED, persistResult Y) only from the launch path (MS:733-766).
- MrpEvent (PK mrpId, productId, eventDate, mrpEventTypeId; manufacturing-entitymodel.xml:199-225). quantity is floating-point, written via doubleValue (InventoryEventPlannedServices.java:72, 79). isLate "Y"/"N" (line 75). Rows by type:
  - SALES_ORDER_SHIP, qty = -(reservedQuantity, else ship group qty minus cancelQuantity), from OrderHeaderItemAndShipGroup where orderTypeId=SALES_ORDER, oiStatusId=ITEM_APPROVED, facilityId (MS:164-217). In that view facilityId is InventoryItem.facilityId reached through the reservation (O/entitydef/entitymodel_view.xml:660-716), so an unreserved line is not picked up. reservedQuantity is the reservation quantity; cancelQuantity is the ship group assoc cancel quantity. Date order: shipByDate, shipAfterDate, item shipBeforeDate, item shipAfterDate, estimatedDeliveryDate, else now or now+defaultYearsOffset (MS:197-212, 156-162). eventName "orderId-orderItemSeqId".
  - PROD_REQ_RECP: approved PRODUCT_REQUIREMENT at facilityId, qty = Requirement.quantity, date requiredByDate else now (MS:226-255).
  - PUR_ORDER_RECP: PURCHASE_ORDER items ITEM_APPROVED shipping to a facility contact mech, qty minus cancel minus ShipmentReceipt accepted/rejected, date = OrderDeliverySchedule.estimatedReadyDate (item row, then order row), else item estimatedDeliveryDate, else now (MS:263-334).
  - MANUF_ORDER_REQ (component demand of open production runs, WEGS_CREATED, goods type PRUNT_PROD_NEEDED; qty = consumed - estimatedQuantity) (MS:339-377).
  - MANUF_ORDER_RECP (qtyToProduce - qtyProduced, goods type PRUN_PROD_DELIV, workEffortTypeId PROD_ORDER_HEADER; skips PRUN_CLOSED/COMPLETED/CANCELLED) (MS:382-423).
  - REQUIRED_MRP qty 0 for ProductFacility rows with no events and QOH < minimumStock (MS:429-465).
  - SALES_FORECAST qty = -detail qty, date = CustomTimePeriod.fromDate, facilityId null, facility owner party = SalesForecast.organizationPartyId (MS:470-524).
  - INITIAL_QOH per product, qty = findProductMrpQoh, date now (MS:1320-1323).
  - MRP_REQUIREMENT: BOM component demand, qty = -component qty, only if ProductAssoc active at that date (MS:664-672).
  - PROP_MANUF_O_RECP / PROP_PUR_O_RECP: proposal, qty = ProposedOrder qty, facilityId null, eventName "*requirementId (startDate)*" (MS:1467-1477).
  - ERROR: eventName = message, via logMrpError (MS:613-627).
- Requirement via createRequirement as UserLogin "system" (Java/mrp/ProposedOrder.java:312-317): statusId REQ_PROPOSED; requirementTypeId INTERNAL_REQUIREMENT if built else PRODUCT_REQUIREMENT; facilityId = manufacturingFacilityId if built else facilityId; productId, requiredByDate, requirementStartDate, quantity; description "MRP_"+mrpName or "Automatically generated by MRP" (ProposedOrder.java:300-311).
- RequirementStatus row: async ECA on createRequirement/updateRequirement (O/servicedef/secas.xml:352-359).
- PRODUCT_REQUIREMENT with productId also fires autoAssignRequirementToSupplier sync (O/servicedef/secas.xml:360-364).

initMrpEvents deletes (MS:88-146)
- ALL MrpEvent rows, every mrpId (MS:90-97).
- Requirement PRODUCT_REQUIREMENT, REQ_PROPOSED at facilityId, with their RequirementRole and RequirementStatus (MS:107-127).
- Requirement INTERNAL_REQUIREMENT, REQ_PROPOSED at facilityId, with RequirementStatus (MS:129-146).

createProductionRunFromRequirement
- Calls createProductionRun with productId, pRQuantity, startDate = requirement.requirementStartDate, facilityId = requirement.facilityId, workEffortName = requirement.description cut to 50 chars (PRS:2666-2685).
- createProductionRun writes WorkEffort (PROD_ORDER_HEADER, purpose WEPT_PRODUCTION_RUN, currentStatusId PRUN_CREATED, quantityToProduce) (PRS:273-283), WorkEffortGoodStandard (PRUN_PROD_DELIV, WEGS_CREATED, estimatedQuantity) (PRS:297-304), then task WorkEfforts per routing task (PRS:315+).
- It does not change Requirement status and writes no link between Requirement and WorkEffort (no WorkRequirementFulfillment in PRS; grep empty).
approveRequirement / updateRequirement: Requirement.statusId = REQ_APPROVED (PRS:2620-2624).

## 4. Preconditions and failure modes

- Permission: MANUFACTURING_CREATE on executeMrp, launchMrpRun, createProductionRun (SD:32,70; services_production_run.xml:85). createMrpRunLogAndTrackerBeforeQueueingMrp needs it too (SD:56). createRequirement needs ORDERMGR_CREATE, so ProposedOrder runs it as "system"; that UserLogin must exist (ProposedOrder.java:315-316). If it fails, the error is only logged and no requirement is made (lines 318-327).
- No facilityId and no facilityGroupId: error ManufacturingMrpFacilityNotAvailable (MS:1174; launchMrpRun MS:801-803).
- facilityGroupId path: group must exist (MS:1186), have members (MS:1193), and contain a WAREHOUSE facility and a PLANT facility; first of each wins (MS:1202-1207). Otherwise error ManufacturingMrpFacilityOrManufacturingFacilityNotAvailable (MS:1219-1224). With facilityId, the plant = the same facility (MS:1216).
- Unknown facilityId: initMrpEvents does facility.get("ownerPartyId") on a null (MS:472-476), a NullPointerException. StandardJavaEngine wraps it in GenericServiceException (StandardJavaEngine.java:116-118), executeMrp catches that (MS:1259-1263), marks MrpRunLog SERVICE_FAILED and returns an error result; it does not rethrow. The RuntimeException catch and rethrow (MS:1505-1509) is for other failures. Read from code, not run.
- Errors from initMrpEvents or getManufacturingComponents come back as an error result plus MrpRunLog SERVICE_FAILED (MS:1254-1258, 1349-1353).
- Per-product problems do not fail the run. They write MrpEvent ERROR rows: QOH lookup failure (MS:560) and "No ProductFacility record for [facility]; no requirement created." (MS:1463-1466).
- A requirement is created only if a ProductFacility row exists for (product, facilityId) (MS:1457-1459). Built product with no ProductFacility: no requirement and no ERROR row (MS:1463 requires !isBuilt).
- WIP products (productTypeId WIP) never get a requirement (ProposedOrder.java:281-284).
- Built product with no routing: logs "No routing found" and the start date stays = required date (ProposedOrder.java:203-206, 235). Later createProductionRun fails with ManufacturingProductRoutingNotExist (PRS:234-236) or ManufacturingRoutingHasNoRoutingTask (PRS:237-239).
- createProductionRunFromRequirement: requirement missing: ManufacturingRequirementNotExists (PRS:2653-2655). Not INTERNAL_REQUIREMENT: returns success with no productionRunId (PRS:2656-2658). Requirement without requirementStartDate or facilityId: createProductionRun input validation fails (startDate and facilityId required, services_production_run.xml:88-89).
- Status moves must be in StatusValidChange; REQ_PROPOSED to REQ_APPROVED is valid (OrderSeedData.xml:255).
- Seed data needed: MrpEventType rows (D/data/seed/ManufacturingSeedData.xml:22-34; FK MRPEV_TYP), SERVICE_* statuses (framework/service/data/ScheduledServiceData.xml:23-27), JOB_T_* statuses (same file:34-40), REQ_* statuses (OrderSeedData.xml:250-254), RequirementTypes (OrderSeedData.xml:98-102).

## 5. How trunk tests call it

- No trunk test runs executeMrp, initMrpEvents or launchMrpRun end to end. Grep over applications/framework/plugins finds only these:
- M/src/test/groovy/org/apache/ofbiz/manufacturing/test/ProductionRunTests.groovy:533-581 testCreateProductionRunForRequirement. Data: UserLogin TestSupplyAdmin (group SUPPLYADMIN; M/testdef/data/ManufacturingTestsData.xml:46-49), product PROD_MANUF, facility WebStoreWarehouse. Steps: createRequirement {productId, requirementTypeId=INTERNAL_REQUIREMENT, facilityId, requirementStartDate=now+1 day} (lines 542-551); updateRequirement {statusId=REQ_APPROVED} (553); createProductionRunFromRequirement {requirementId} called by hand because "tests run in an uncommitted transaction" so the commit ECA does not fire (556-557). Asserts: WorkEffort PROD_ORDER_HEADER, facilityId, PRUN_CREATED, quantityToProduce 1.0 (561-572); WorkEffortGoodStandard PRUN_PROD_DELIV estimatedQuantity 1.0 (574-580).
- M/src/test/groovy/org/apache/ofbiz/manufacturing/test/MrpServicesTests.groovy:33-49: MrpServices.isProposedOrderLate with a stubbed GenericValue (51-86). Suite registration: M/testdef/MrpTests.xml:23-25 lists only this class.
- M/src/test/groovy/org/apache/ofbiz/manufacturing/api/MrpPlanningServicesTests.groovy: unit tests of the Groovy read helpers and string checks of source text. Examples: launch uses launchMrpRun in REST and controller (424-434); executeMrp, createMrpRunLogAndTracker and launchMrpRun keep the CREATE permission-service (448-470); stock-policy run is not marked late (821-843). It is not listed in any testdef file found by grep.

## 6. Pitfalls

1. initMrpEvents erases every MrpEvent row of every earlier run, not only this mrpId (MS:90-97). Event history of old runs is gone after each run. MrpRunLog stays, so keep results in MrpRunLog or in Requirement, not in MrpEvent.
2. initMrpEvents deletes proposed requirements only where Requirement.facilityId = the warehouse (MS:108-110, 130-131). A built product's INTERNAL_REQUIREMENT is created at manufacturingFacilityId (ProposedOrder.java:302). With facilityGroupId (warehouse differs from plant) old REQ_PROPOSED internal requirements in the plant are not deleted and pile up (read from code, not run). With facilityId alone the two ids are equal (MS:1216).
3. Approving changes the next run's input. REQ_APPROVED PRODUCT_REQUIREMENT becomes supply PROD_REQ_RECP (MS:226-255). Approved but unordered requirements are therefore counted as supply.
4. Do not expect approveRequirement to honor quantity (PRS:2605-2624). To build a different quantity call createProductionRunFromRequirement {requirementId, quantity} (PRS:2643, 2660-2661).
5. createProductionRunFromRequirement has no guard against a second call: each call creates a new production run (PRS:2634-2704, no existing-run check). The approval ECA fires only on a status change into REQ_APPROVED (secas.xml:26 oldStatusId not-equals REQ_APPROVED), so approve once.
6. In tests the ECA does not fire. Call createProductionRunFromRequirement yourself (ProductionRunTests.groovy:556-557).
7. A proposed requirement is a REQ_PROPOSED row, not an order. ECA fires on REQ_APPROVED only. Creating a requirement directly with statusId REQ_APPROVED and INTERNAL_REQUIREMENT also builds a production run at once (secas.xml:29-33).
8. isProposedOrderLate (MS:633-638) is not called by executeMrp. The isLate flag comes from requirementStartDate < now (MS:1477). Only tests call the helper (MrpServicesTests.groovy:39, 48; MrpPlanningServicesTests.groovy:830, 842).
9. Demand quantities are negative, supply positive (MS:180, 185, 511). A plugin writing events through createMrpEvent must follow this sign, and must put every event type in MrpEventType first.
10. Same PK adds, not replaces: createMrpEvent on an existing (mrpId, productId, eventDate, type) adds quantity (InventoryEventPlannedServices.java:78-79). Dates must match to the millisecond to be distinct rows.
11. executeMrp ignores a facility for MrpEvent product lookups other than the warehouse: ProductFacility is read at facilityId (MS:1310-1311), not the plant. Reorder quantity default is -1 and minimumStock 0 without a ProductFacility (MS:1338-1341).
12. Product.billOfMaterialLevel must be set. Null is treated as level 0 (MS:1270-1273). Unset levels put components in the same pass as their parent, so component demand from MRP_REQUIREMENT rows may not be seen. Run initLowLevelCode first (services_bom.xml:92-95) (consequence inferred from the loop at MS:1266-1493).
13. msgResult is always empty (MS:1496-1497). Success means the run finished, not that requirements exist. Read MrpRunLog.proposedRequirementCount and mrpEventCount (MS:1117-1118) and check MrpEvent rows of type ERROR for the mrpId.
14. MrpRunLog.mrpId is filled only at finish (MS:1105-1107). During the run, or if it failed before MS:1240, it is null. Find run data by mrpRunLogId, then use its mrpId.
15. Use launchMrpRun for async work. A hand-made runAsync of executeMrp needs a committed MrpRunLog, RuntimeData and JobTracker first, which is why createMrpRunLogAndTrackerBeforeQueueingMrp runs in a new transaction (SD:53; MS:813-834).
16. findProductMrpQoh service definition does not match its Java method signature (SD:102-107 vs MS:541-546). Calling the service will not work as defined; use getInventoryAvailableByFacility {productId, facilityId} (MS:552) directly.
17. mrpName only reaches the Requirement description ("MRP_" prefix; ProposedOrder.java:307-308) and MrpRunLog.mrpName (MS:707-708). It is not an identifier; mrpId is the key.
