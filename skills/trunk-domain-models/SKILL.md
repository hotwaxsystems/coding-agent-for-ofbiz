---
name: trunk-domain-models
description: |
  How Apache OFBiz trunk models the accounting, inventory and manufacturing domains: each domain
  object's entities, keys, relations, seed types and data patterns, with file:line.
  Use when
  - Writing data statements and mapping them to trunk for an accounting or
    inventory or manufacturing activity.
  - Deciding whether a fact needs a new entity or field, before raising a flag.
  - Reviewing a design that names, adds or changes accounting, inventory or
    manufacturing records.
---

## Goal
Map a business fact to the record trunk already uses for it. Read the domain
object's reference before you name a record or raise a flag.

## How to use
1. Find the domain object in the index below.
2. Read its reference file: trunk's physical model with `file:line`, then the
   data patterns.
3. Check "Facts that map" for the common traps.
4. Confirm every record in the trunk checkout at the commit you cite. The
   references were written against trunk 9a8596393f.

## Index: accounting
| Object | Trunk entities (main) | Reference |
| :--- | :--- | :--- |
| GL account, chart of accounts | GlAccount, GlAccountOrganization, GlAccountClass, GlAccountType | `references/accounting/L1.md` |
| Accounting transaction | AcctgTrans, AcctgTransEntry, AcctgTransType, GlJournal, GlFiscalType | `references/accounting/L2.md` |
| Fiscal period, balances | CustomTimePeriod, PeriodType, GlAccountHistory | `references/accounting/L3.md` |
| Company accounting settings | PartyAcctgPreference, GlAccountTypeDefault, PartyGlAccount | `references/accounting/L4.md` |
| GL reconciliation | GlReconciliation, GlReconciliationEntry | `references/accounting/L5.md` |
| Product average cost | ProductAverageCost, ProductAverageCostType | `references/accounting/L6.md` |
| Settlement terms | SettlementTerm | `references/accounting/L7.md` |
| Financial account | FinAccount, FinAccountType, FinAccountRole, FinAccountStatus | `references/accounting/F1.md` |
| Financial account transaction, hold | FinAccountTrans, FinAccountTransType, FinAccountAuth | `references/accounting/F2.md` |
| Invoice and its parties | Invoice, InvoiceType, InvoiceRole, InvoiceStatus | `references/accounting/I1.md` |
| Invoice item | InvoiceItem, InvoiceItemType, InvoiceItemAssoc, InvoiceItemTypeGlAccount | `references/accounting/I2.md` |
| Invoice terms | InvoiceTerm, InvoiceTermAttribute | `references/accounting/I3.md` |
| Payment method | PaymentMethod, CreditCard, EftAccount, GiftCard | `references/accounting/P1.md` |
| Payment and application | Payment, PaymentType, PaymentApplication, Deduction | `references/accounting/P2.md` |
| Payment group | PaymentGroup, PaymentGroupMember | `references/accounting/P3.md` |
| Billing account | BillingAccount, BillingAccountRole, BillingAccountTerm | `references/accounting/P4.md` |
| Payment gateway | PaymentGatewayConfig, PaymentGatewayResponse | `references/accounting/P5.md` |
| Budget | Budget, BudgetItem, BudgetRole, BudgetStatus, GlBudgetXref | `references/accounting/B1.md` |
| Budget review, revision | BudgetReview, BudgetRevision, BudgetRevisionImpact | `references/accounting/B2.md` |
| Budget scenario | BudgetScenario, BudgetScenarioRule, BudgetScenarioApplication | `references/accounting/B3.md` |
| Fixed asset | FixedAsset, FixedAssetType, PartyFixedAssetAssignment | `references/accounting/A1.md` |
| Depreciation, standard cost | FixedAssetDepMethod, FixedAssetStdCost | `references/accounting/A2.md` |
| Maintenance, meters | FixedAssetMaint, FixedAssetMeter | `references/accounting/A3.md` |
| Accommodation | AccommodationClass, AccommodationMap, AccommodationSpot | `references/accounting/A4.md` |
| Tax authority | TaxAuthority, TaxAuthorityAssoc, PartyTaxAuthInfo | `references/accounting/T1.md` |
| Tax rate | TaxAuthorityRateProduct, TaxAuthorityRateType | `references/accounting/T2.md` |
| Rate | RateType, RateAmount, PartyRate | `references/accounting/R1.md` |

## Index: inventory
| Object | Trunk entities (main) | Reference |
| :--- | :--- | :--- |
| Facility and locations | Facility, FacilityLocation, Container | `references/inventory/V1.md` |
| Facility groups | FacilityGroup, FacilityGroupMember, FacilityGroupRollup | `references/inventory/V2.md` |
| Product at a facility | ProductFacility, ProductFacilityLocation | `references/inventory/V3.md` |
| Inventory item, lot | InventoryItem, InventoryItemType, InventoryItemStatus, Lot | `references/inventory/V4.md` |
| Inventory item detail | InventoryItemDetail | `references/inventory/V5.md` |
| Physical count, variance | PhysicalInventory, InventoryItemVariance, VarianceReason | `references/inventory/V6.md` |
| Transfer between facilities | InventoryTransfer | `references/inventory/V7.md` |
| Receiving | ShipmentReceipt, ShipmentReceiptRole, RejectionReason | `references/inventory/V8.md` |
| Issuing, producing | ItemIssuance, WorkEffortInventoryProduced | `references/inventory/V9.md` |
| Reservation | OrderItemShipGrpInvRes, InventoryItemTempRes, WorkEffortInventoryAssign | `references/inventory/V10.md` |
| Picking | Picklist, PicklistBin, PicklistItem, PicklistStatus | `references/inventory/V11.md` |
| Labels | InventoryItemLabelType, InventoryItemLabel, InventoryItemLabelAppl | `references/inventory/V12.md` |
| Supplier, reorder | SupplierProduct, SupplierPrefOrder, ReorderGuideline | `references/inventory/V13.md` |

## Index: manufacturing

| Domain object | Main trunk records | Reference |
| :--- | :--- | :--- |
| Bill of materials | ProductAssoc (MANUF_COMPONENT), ProductManufacturingRule | `references/manufacturing/M1.md` |
| Configurable product | ProductConfig, ProductConfigItem, ProductConfigOption, ProductConfigConfig | `references/manufacturing/M2.md` |
| Machine, work center | FixedAsset (PRODUCTION_EQUIPMENT, GROUP_EQUIPMENT), FixedAssetStdCost | `references/manufacturing/M3.md` |
| Working calendar | TechDataCalendar, TechDataCalendarWeek, TechDataCalendarExcDay | `references/manufacturing/M4.md` |
| Routing, routing task | WorkEffort (ROUTING, ROU_TASK), WorkEffortAssoc, WorkEffortGoodStandard, WorkEffortFixedAssetStd | `references/manufacturing/M5.md` |
| Production run | WorkEffort (PROD_ORDER_HEADER, PROD_ORDER_TASK), WorkOrderItemFulfillment | `references/manufacturing/M6.md` |
| Material issue, output | WorkEffortInventoryAssign, WorkEffortInventoryProduced | `references/manufacturing/M7.md` |
| Standard cost | CostComponent, CostComponentCalc, WorkEffortCostCalc, ProductCostComponentCalc | `references/manufacturing/M8.md` |
| Requirement | Requirement, RequirementStatus, WorkRequirementFulfillment, OrderRequirementCommitment | `references/manufacturing/M9.md` |
| MRP run and events | MrpRunLog, MrpEvent, MrpEventType | `references/manufacturing/M10.md` |

## Facts that map
Each line was checked by an adversarial review against trunk 9a8596393f.

| Business fact | Trunk records |
| :--- | :--- |
| A FIFO cost layer per receipt | `InventoryItem`: `unitCost`, `accountingQuantityTotal`, `datetimeReceived`; trunk's COGS FIFO loop reads it |
| A stock move inside one warehouse | trunk's `processPhysicalStockMove`: a pair of `InventoryItemDetail` rows; the task is a `WorkEffort` (not `InventoryTransfer`, which is for moves between facilities) |
| A department on a journal line | an internal organization `Party` rolled up by `PartyRelationship` GROUP_ROLLUP, on `AcctgTransEntry.organizationPartyId`; the period close then needs a service change |
| Money limits for a person or group | `Agreement` + `AgreementItem` (`currencyUomId`) + dated `AgreementTerm` rows, as trunk's commission agreements |
| A lease | `Agreement` with a lease type, `AgreementTerm` rows, the right-of-use asset as a `FixedAsset`, postings as `AcctgTrans` |
| An imported file, its format and fingerprint | `Content`, `DataResource`, `DataResourceMetaData` with a new predicate seed value |
| A planned task, wave or count plan | `WorkEffort` with its type, purpose, status, `WorkEffortPartyAssignment` and `WorkEffortAssoc` |
| One counting event | `PhysicalInventory` with `InventoryItemVariance` and `VarianceReason` |
| Kit to stock | trunk's production run records: `WorkEffort`, `WorkEffortGoodStandard`, `WorkEffortInventoryAssign`, `WorkEffortInventoryProduced` |
| A transfer requirement's two sites | `Requirement.facilityId` is the site that needs the stock; trunk's `createTransferFromRequirement` reads it as the destination |
| A proposed order is late | `MrpEvent.isLate` only means the order should have started before the run started (`MrpServices.isProposedOrderLate`); lateness against a demand date is not stored |
| Who changed a field, and when | `EntityAuditLog`; switching it on for an existing field needs an extend-entity, which is a flag for the Expert User |

## Known gaps
Reviews confirmed no honest trunk home for these. Each is a flag for the
Expert User, never a silent new entity:
- a set of books inside one company (a second book is not a second organization);
- a link from a reversing entry to the entry it reverses;
- a bank's own statement and its lines;
- a period lock per kind of posting;
- a link from a picklist to its wave;
- a route between two facilities without a product (only the product-keyed
  `ProductFacilityAssoc` exists);
- an MRP planning policy for a site, and a planning mode or horizon on an
  MRP run;
- a facility on an MRP event (its key is mrpId, productId, eventDate and
  mrpEventTypeId, so two sites' events for one product and date merge).

## Not covered here
Records outside these three domains, notably `WorkEffort`, `Agreement`,
`Content` and `Party`, are used above but not taught in full. Use the
`udm-patterns` skill and trunk for them.
