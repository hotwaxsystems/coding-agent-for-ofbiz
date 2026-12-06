# Universal Data Model patterns in OFBiz trunk

Every entity of the Universal Data Model (UDM) in Len Silverston, *The Data Model Resource Book*, volume 1 (chapters 2 to 9) and volume 3 (chapters 1 to 9), with the Apache OFBiz trunk record that carries it. `SKILL.md` beside this file says how to use it.

## The columns

- **Book entity**: the entity name as the book writes it, including its own spellings.
- **Book**: where the book first names it. `V1 ch3` is volume 1, chapter 3. `V1 app A` is volume 1, Appendix A only.
- **How**: `entity` means a trunk entity carries it. `type` means a seeded type or enumeration value carries it. `field` means a field on a record carries it. `none` means no trunk record carries it; a record in brackets is the one that would hold it, but its value is not seeded.
- **Trunk record**: the entity, or `Entity.field` for a type or a field. The note names the seeded value.
- **Note**: why, in a few words.

Mapped against trunk's framework and applications entity definitions and seed data at commit 9a8596393f (2026-11-02), on 2026-12-05: 628 book entities; 270 entity, 264 type, 13 field, 81 none.

| Book entity | Book | How | Trunk record | Note |
| :--- | :--- | :--- | :--- | :--- |
| ACCESSORY | V3 ch5 | type | `ProductAssoc.productAssocTypeId` | PRODUCT_ACCESSORY seeded; no ACCESSORY ProductType |
| ACCOUNTING PERIOD | V1 ch8 | entity | `CustomTimePeriod` | Fiscal periods by periodTypeId, e.g. FISCAL_MONTH |
| ACCOUNTING TRANSACTION | V1 ch8 | entity | `AcctgTrans` | Header of posted accounting transaction |
| ACCOUNTING TRANSACTION TYPE | V1 ch8 | entity | `AcctgTransType` | Seeded tree INTERNAL_ACCTG_TRANS / EXTERNAL_ACCTG_TRANS |
| ACTIVITY | V1 ch2 | type | `WorkEffort.workEffortTypeId` | WorkEffortType ACTIVITY seeded |
| ACTIVITY REQUEST | V1 ch2 | type | `CommunicationEventPurpose.communicationEventPrpTypId` | ACTIVITY_REQUEST purpose type seeded |
| ADDENDUM | V1 ch4 | entity | `Addendum` | Addendum to agreement or agreement item |
| AGENT | V1 ch2 | type | `PartyRole.roleTypeId` | RoleType AGENT seeded |
| AGREEMENT | V1 ch2 | entity | `Agreement` | Agreement header between two party roles |
| AGREEMENT EXHIBIT | V1 ch4 | type | `AgreementItem.agreementItemTypeId` | AgreementItemType AGREEMENT_EXHIBIT seeded |
| AGREEMENT GEOGRAPHICAL APPLICABILITY | V1 ch4 | entity | `AgreementGeographicalApplic` | Agreement item applies to a Geo |
| AGREEMENT ITEM | V1 ch4 | entity | `AgreementItem` | Item within an agreement |
| AGREEMENT ORGANIZATION APPLICABILITY | V1 ch4 | entity | `AgreementPartyApplic` | Agreement item applies to a party |
| AGREEMENT PRICING PROGRAM | V1 ch4 | type | `AgreementItem.agreementItemTypeId` | AgreementItemType AGREEMENT_PRICING_PR seeded |
| AGREEMENT PRODUCT APPLICABILITY | V1 ch4 | entity | `AgreementProductAppl` | Agreement item applies to a product, with price |
| AGREEMENT ROLE | V1 ch2 | entity | `AgreementRole` | Party in role on an agreement |
| AGREEMENT ROLE TYPE | V1 ch2 | entity | `RoleType` | Shared RoleType; no agreement-specific subtree |
| AGREEMENT SECTION | V1 ch4 | type | `AgreementItem.agreementItemTypeId` | AgreementItemType AGREEMENT_SECTION seeded |
| AGREEMENT TERM | V1 ch4 | entity | `AgreementTerm` | Term on agreement or item, typed by TermType |
| AGREEMENT TYPE | V1 ch4 | entity | `AgreementType` | Seeded e.g. SALES_AGREEMENT, PURCHASE_AGREEMENT |
| AMORTIZATION | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | AcctgTransType AMORTIZATION seeded |
| ASSOCIATION | V1 ch2 | type | `PartyRole.roleTypeId` | RoleType ASSOCIATION seeded |
| BANK ACCOUNT | V1 ch7 | type | `FinAccount.finAccountTypeId` | FinAccountType BANK_ACCOUNT seeded |
| BASE PRICE | V1 ch3 | type | `ProductPrice.productPriceTypeId` | DEFAULT_PRICE and LIST_PRICE seeded |
| BENEFIT TYPE | V1 ch9 | entity | `BenefitType` | Seeded HEALTH, VACATION, SICK_LEAVE |
| BILL OF LADING | V1 ch5 | type | `Document.documentTypeId` | DocumentType BILL_OF_LADING seeded under SHIPPING_DOCUMENT |
| BILL TO CUSTOMER | V1 ch2 | type | `PartyRole.roleTypeId` | RoleType BILL_TO_CUSTOMER seeded |
| BILLING ACCOUNT | V1 ch7 | entity | `BillingAccount` | Account billed for orders and invoices |
| BILLING ACCOUNT ROLE | V1 ch7 | entity | `BillingAccountRole` | Dated party role on billing account |
| BILLING ACCOUNT ROLE TYPE | V1 ch7 | entity | `RoleType` | Shared RoleType; no billing-account subtree |
| BILLING FEATURE | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | ProductFeatureType BILLING_FEATURE seeded |
| BRAND | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | ProductFeatureType BRAND seeded |
| BUDGET | V1 ch4 | entity | `Budget` | Budget for a CustomTimePeriod |
| BUDGET ITEM | V1 ch8 | entity | `BudgetItem` | Amount line within a budget |
| BUDGET ITEM TYPE | V1 ch8 | entity | `BudgetItemType` | Entity exists; REQUIREMENT_BUDGET_A seeded |
| BUDGET REVIEW | V1 ch8 | entity | `BudgetReview` | Party review of budget with result |
| BUDGET REVIEW RESULTS TYPE | V1 app A | entity | `BudgetReviewResultType` | Seeded BGR_ACCEPTED, BGR_REJECTED |
| BUDGET REVISION | V1 ch8 | entity | `BudgetRevision` | Dated revision of a budget |
| BUDGET REVISION IMPACT | V1 ch8 | entity | `BudgetRevisionImpact` | Revised amount per budget item |
| BUDGET ROLE | V1 ch8 | entity | `BudgetRole` | Party in role on a budget |
| BUDGET ROLE TYPE | V1 ch8 | type | `RoleType.parentTypeId` | RoleType subtree under BUDGET seeded, e.g. BUDGET_MGR |
| BUDGET SCENARIO | V1 ch8 | entity | `BudgetScenario` | Named what-if scenario |
| BUDGET SCENARIO APPLICATION | V1 ch8 | entity | `BudgetScenarioApplication` | Scenario applied to budget item |
| BUDGET SCENARIO RULE | V1 ch8 | entity | `BudgetScenarioRule` | Scenario change per budget item type |
| BUDGET STATUS | V1 ch8 | entity | `BudgetStatus` | Dated status history of a budget |
| BUDGET STATUS TYPE | V1 ch8 | type | `StatusItem.statusTypeId` | BUDGET_STATUS with BG_CREATED..BG_REJECTED seeded |
| BUDGET TYPE | V1 ch8 | entity | `BudgetType` | Seeded CAPITAL_BUDGET, OPERATING_BUDGET |
| BUILDING | V1 ch2 | type | `Facility.facilityTypeId` | FacilityType BUILDING seeded |
| BUSINESS RULE | V3 ch8,9 | none |  | No generic rule entity; only price, promo, budget rules |
| BUSINESS RULE CATEGORY | V3 ch8,9 | none |  | No rule grouping entity |
| BUSINESS RULE CATEGORY CLASSIFICATION | V3 ch8,9 | none |  | No generic rule or rule category entity |
| BUSINESS RULE CATEGORY TYPE | V3 ch8,9 | none |  | No generic rule or rule category entity |
| BUSINESS RULE FACTOR | V3 ch8,9 | none |  | Only domain conditions, e.g. ProductPriceCond |
| BUSINESS RULE OUTCOME | V3 ch8,9 | none |  | Only domain actions, e.g. ProductPriceAction |
| BUSINESS RULE ROLE | V3 ch8 | none |  | No generic rule entity |
| BUSINESS RULE ROLE TYPE | V3 ch9 | none |  | No generic rule entity |
| CANTON | V3 ch7,9 | none | (`Geo.geoTypeId`) | record exists, no value seeded; no CANTON GeoType |
| CAPITAL BUDGET | V1 ch8 | type | `Budget.budgetTypeId` | BudgetType CAPITAL_BUDGET seeded |
| CAPITALIZATION | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | AcctgTransType CAPITALIZATION seeded |
| CARRIER | V1 ch5 | type | `PartyRole.roleTypeId` | RoleType CARRIER seeded |
| CARRIER SHIPMENT METHOD | V1 ch5 | entity | `CarrierShipmentMethod` | Carrier party plus ShipmentMethodType |
| CASE | V1 ch2 | none |  | No case entity; CustRequest is UDM request, not case |
| CASE ROLE | V1 ch2 | none |  | No case entity |
| CASE ROLE TYPE | V1 ch2 | none |  | No case entity or case role subtree |
| CASE STATUS TYPE | V1 ch2 | none | (`StatusItem.statusTypeId`) | record exists, no value seeded; CASE_STATUS type has no items |
| CERTIFICATION | V1 ch9 | type | `PartyQual.partyQualTypeId` | PartyQualType CERTIFICATION seeded |
| CITY | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeId` | GeoType CITY seeded with Geo rows |
| COLOR | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | ProductFeatureType COLOR seeded |
| COMMUNICATION EVENT | V1 ch2 | entity | `CommunicationEvent` | Contact between parties, typed and with status |
| COMMUNICATION EVENT PURPOSE | V1 ch2 | entity | `CommunicationEventPurpose` | Purpose of a communication event |
| COMMUNICATION EVENT PURPOSE TYPE | V1 ch2 | entity | `CommunicationEventPrpTyp` | Seeded e.g. CONFERENCE, SUPPORT_CALL, MEETING |
| COMMUNICATION EVENT ROLE | V1 ch2 | entity | `CommunicationEventRole` | Party, role and contact mech per event |
| COMMUNICATION EVENT ROLE TYPE | V1 ch2 | type | `RoleType.parentTypeId` | COMMEVENT_ROLE subtree seeded: ORIGINATOR, ADDRESSEE, CC, BCC |
| COMMUNICATION EVENT STATUS TYPE | V1 ch2 | type | `StatusItem.statusTypeId` | COM_EVENT_STATUS items seeded |
| COMMUNICATION EVENT TYPE | V3 ch8 | entity | `CommunicationEventType` | Seeded e.g. EMAIL_COMMUNICATION, PHONE_COMMUNICATION |
| COMMUNICATION EVENT WORK EFFORT | V1 ch2 | entity | `CommunicationEventWorkEff` | Links communication event to work effort |
| COMPETITOR | V1 ch2 | type | `PartyRole.roleTypeId` | RoleType COMPETITOR seeded |
| CONFERENCE | V1 ch2 | type | `CommunicationEventPurpose.communicationEventPrpTypId` | CONFERENCE purpose type seeded |
| CONTACT | V1 ch2 | type | `PartyRole.roleTypeId` | RoleType CONTACT seeded |
| CONTACT MECHANISM | V1 ch2; V3 ch1,7,9 | entity | `ContactMech` | Supertype; infoString holds electronic addresses |
| CONTACT MECHANISM APPLICATION | V3 ch7 | entity | `OrderContactMech` | One of many: OrderContactMech, ShipmentContactMech, InvoiceContactMech |
| CONTACT MECHANISM BOUNDARY | V3 ch7 | entity | `PostalAddressBoundary` | Postal address within a Geo, many-to-many |
| CONTACT MECHANISM CATEGORY | V3 ch7,9 | none |  | Only one ContactMechType per contact mech; no categories |
| CONTACT MECHANISM CATEGORY CLASSIFICATION | V3 ch7,9 | none |  | No contact mech category link entity |
| CONTACT MECHANISM CATEGORY TYPE | V3 ch7,9 | none |  | No contact mech category scheme |
| CONTACT MECHANISM LINK | V1 ch2 | entity | `ContactMechLink` | Links one contact mech to another |
| CONTACT MECHANISM PURPOSE | V3 ch7,9 | entity | `PartyContactMechPurpose` | Also FacilityContactMechPurpose; dated purpose per usage |
| CONTACT MECHANISM PURPOSE TYPE | V1 ch2; V3 ch7,9 | entity | `ContactMechPurposeType` | Seeded e.g. SHIPPING_LOCATION, PRIMARY_EMAIL |
| CONTACT MECHANISM TYPE | V1 ch2; V3 ch7,9 | entity | `ContactMechType` | Seeded POSTAL_ADDRESS, TELECOM_NUMBER, EMAIL_ADDRESS etc. |
| CONTACT MECHANISM USAGE | V3 ch7 | entity | `PartyContactMech` | Party uses contact mech, dated |
| CONTACT MECHANISM USAGE TYPE | V3 ch7,9 | none |  | No business/personal usage type; purposes only |
| CONTAINER | V1 ch3; V3 ch1 | entity | `Container` | Container in a facility; InventoryItem.containerId points to it |
| CONTAINER TYPE | V1 ch3 | entity | `ContainerType` | Entity exists; no values seeded |
| CONTEXTUAL ROLE | V3 ch3 | entity | `OrderRole` | One of many: OrderRole, AgreementRole, BudgetRole, FacilityParty |
| CONTINENT | V3 ch7,9 | none | (`Geo.geoTypeId`) | record exists, no value seeded; no CONTINENT GeoType |
| CONTRACTOR | V1 ch2 | type | `PartyRole.roleTypeId` | RoleType CONTRACTOR seeded |
| CORPORATION | V1 ch2; V3 ch1 | type | `Party.partyTypeId` | PartyType CORPORATION seeded under LEGAL_ORGANIZATION |
| COST COMPONENT TYPE | V1 ch3 | entity | `CostComponentType` | Seeded e.g. MAT_COST, LABOR_COST |
| COUNTRY | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeId` | GeoType COUNTRY seeded with Geo rows |
| COUNTY | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeId` | GeoType COUNTY seeded with Geo rows |
| COUNTY CITY | V1 ch2; V3 ch7 | type | `Geo.geoTypeId` | GeoType COUNTY_CITY seeded with Geo rows |
| CREDIT LINE | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | AcctgTransType CREDIT_LINE seeded |
| CREDIT MEMO | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | AcctgTransType CREDIT_MEMO seeded |
| CURRENCY MEASURE | V1 ch3 | type | `Uom.uomTypeId` | UomType CURRENCY_MEASURE seeded |
| CURRENCY TYPE | V3 ch8 | type | `Uom.uomTypeId` | UomType CURRENCY_MEASURE seeded, e.g. USD |
| CUSTOMER | V1 ch2; V3 ch2,9 | type | `PartyRole.roleTypeId` | RoleType CUSTOMER seeded |
| CUSTOMER CATEGORY | V3 ch9 | entity | `PartyClassificationGroup` | Party-level group, not customer-role level |
| CUSTOMER CATEGORY CLASSIFICATION | V3 ch9 | entity | `PartyClassification` | Dated party-to-group link |
| CUSTOMER CATEGORY TYPE | V3 ch9 | entity | `PartyClassificationType` | Seeded e.g. INDUSTRY_CLASSIFICAT, SIZE_CLASSIFICATION |
| CUSTOMER INDUSTRY CLASSIFICATION | V3 ch9 | type | `PartyClassificationGroup.partyClassificationTypeId` | INDUSTRY_CLASSIFICAT type seeded |
| CUSTOMER RELATIONSHIP | V1 ch2 | type | `PartyRelationship.partyRelationshipTypeId` | CUSTOMER_REL seeded |
| CUSTOMER REQUIREMENT | V1 ch4 | type | `Requirement.requirementTypeId` | RequirementType CUSTOMER_REQUIREMENT seeded |
| CUSTOMER RETURN | V1 ch5 | type | `Shipment.shipmentTypeId` | ShipmentType SALES_RETURN seeded |
| CUSTOMER RULE | V3 ch9 | none |  | No generic rule entity |
| CUSTOMER SERVICE CALL | V1 ch2 | type | `CommunicationEventPurpose.communicationEventPrpTypId` | CUSTOMER_SERVICE_CAL purpose type seeded |
| CUSTOMER SHIPMENT | V1 ch5 | type | `Shipment.shipmentTypeId` | ShipmentType SALES_SHIPMENT seeded |
| CUSTOMER SIZE | V3 ch9 | type | `PartyClassificationGroup.partyClassificationTypeId` | SIZE_CLASSIFICATION type seeded |
| CUSTOMER STATUS | V3 ch9 | entity | `PartyStatus` | Party-level status history, not per customer role |
| CUSTOMER STATUS TYPE | V3 ch9 | type | `StatusItem.statusTypeId` | PARTY_STATUS items seeded, party-level |
| CUSTOMER TYPE | V3 ch9 | type | `PartyClassificationGroup.partyClassificationTypeId` | TRADE_CLASSIFICATION seeded, retail and wholesale children |
| DATA PROVIDER | V3 ch5 | none | (`PartyRole.roleTypeId`) | record exists, no value seeded; no DATA_PROVIDER RoleType |
| DATE PROVIDER | V3 ch9 | none | (`PartyRole.roleTypeId`) | Likely typo of DATA PROVIDER; no value seeded |
| DECLARATIVE ROLE | V3 ch2 | entity | `PartyRole` | Party declared in a role, e.g. CUSTOMER |
| DEDUCTION | V1 ch9 | entity | `Deduction` | Deduction amount on a payment |
| DEDUCTION TYPE | V1 ch9 | entity | `DeductionType` | Seeded e.g. FED_TAX, INSURANCE |
| DEGREE | V1 ch9 | type | `PartyQual.partyQualTypeId` | PartyQualType DEGREE seeded |
| DELIVERABLE | V1 ch6 | entity | `Deliverable` | Work effort deliverable |
| DELIVERABLE TYPE | V1 ch6 | entity | `DeliverableType` | Entity exists; no values seeded |
| DEPARTMENT | V1 ch2 | type | `PartyRole.roleTypeId` | RoleType DEPARTMENT seeded |
| DEPOSIT | V1 ch7 | type | `FinAccountTrans.finAccountTransTypeId` | FinAccountTransType DEPOSIT seeded |
| DEPRECIATION | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | AcctgTransType DEPRECIATION seeded |
| DEPRECIATION METHOD | V1 ch8 | type | `CustomMethod.customMethodTypeId` | DEPRECIATION_FORMULA methods seeded; FixedAssetDepMethod links asset |
| DESIRED FEATURE | V1 ch4 | entity | `DesiredFeature` | Feature wanted on a requirement |
| DIMENSION | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | ProductFeatureType DIMENSION seeded |
| DISBURSEMENT | V1 ch7 | type | `Payment.paymentTypeId` | PaymentType DISBURSEMENT seeded with children |
| DISBURSEMENT ACCTG TRANS | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | AcctgTransType DISBURSEMENT seeded |
| DISCOUNT ADJUSTMENT | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId` | DISCOUNT_ADJUSTMENT seeded |
| DISCOUNT COMPONENT | V1 ch3 | entity | `ProductPriceRule` | Price rule with conditions and percent actions carries discounts |
| DISTRIBUTION CHANNEL | V1 ch2 | type | `PartyRole.roleTypeId` | RoleType DISTRIBUTION_CHANNEL seeded |
| DISTRIBUTION CHANNEL RELATIONSHIP | V1 ch2 | type | `PartyRelationship.partyRelationshipTypeId` | DISTRIBUTION_CHANNEL relationship type seeded |
| DISTRUBUTOR | V1 app A | type | `PartyRole.roleTypeId` | RoleType DISTRIBUTOR seeded |
| DIVISION | V1 ch2 | type | `PartyRole.roleTypeId` | RoleType DIVISION seeded |
| DOCUMENT | V1 ch5 | entity | `Document` | Stored document typed by DocumentType |
| DOCUMENT TYPE | V1 ch5 | entity | `DocumentType` | Seeded shipping document types |
| DROP SHIPMENT | V1 ch5 | type | `Shipment.shipmentTypeId` | ShipmentType DROP_SHIPMENT seeded |
| EEOC CLASSIFICATION | V1 ch2 | type | `PartyClassificationGroup.partyClassificationTypeId` | EEOC_CLASSIFICATION type seeded |
| ELECTRONIC ADDRESS | V1 ch2; V3 ch1,7,9 | type | `ContactMech.contactMechTypeId` | ELECTRONIC_ADDRESS seeded; ElectronicText name match is wrong |
| EMAIL COMMUNICATION | V1 ch2 | type | `CommunicationEvent.communicationEventTypeId` | EMAIL_COMMUNICATION seeded |
| EMPLOYEE | V1 ch2; V3 ch2 | type | `PartyRole.roleTypeId` | RoleType EMPLOYEE seeded |
| EMPLOYEE PERFORMANCE REVIEW | V1 ch9 | entity | `PerfReview` | Employee performance review by manager |
| EMPLOYMENT | V1 ch2 | entity | `Employment` | Dated employer-employee record |
| EMPLOYMENT AGREEMENT | V1 ch4 | type | `Agreement.agreementTypeId` | AgreementType EMPLOYMENT_AGREEMENT seeded |
| EMPLOYMENT APPLICATION | V1 ch9 | entity | `EmploymentApp` | Application for an employment position |
| EMPLOYMENT APPLICATION SOURCE TYPE | V1 ch9 | entity | `EmploymentAppSourceType` | Seeded e.g. ADV, INTERNET, PER_REF |
| EMPLOYMENT APPLICATION STATUS TYPE | V1 ch9 | none | (`StatusItem.statusTypeId`) | record exists, no value seeded; EMPLOYMENT_APP_STTS has no items |
| END USER CUSTOMER | V1 ch2 | type | `PartyRole.roleTypeId` | RoleType END_USER_CUSTOMER seeded |
| ENTITY | V3 ch3,4,5,6,7 | none |  | Pattern placeholder, not a business record |
| ENTITY ASSOCIATION | V3 ch4 | none |  | No generic association; per-entity tables like ProductAssoc, GeoAssoc |
| ENTITY ASSOCIATION RULE | V3 ch4 | none |  | No association rule record |
| ENTITY ASSOCIATION TYPE | V3 ch4 | none |  | No generic association type; per-entity assoc type tables |
| ENTITY CATEGORY | V3 ch5 | none |  | No generic category; per-domain ProductCategory, PartyClassificationGroup |
| ENTITY CATEGORY CLASSIFICATION | V3 ch5 | none |  | No generic classification; per-domain ProductCategoryMember, PartyClassification |
| ENTITY CATEGORY ROLLUP | V3 ch5 | none |  | No generic rollup; per-domain ProductCategoryRollup |
| ENTITY CATEGORY ROLLUP TYPE | V3 ch5 | none |  | Category rollups are untyped |
| ENTITY CATEGORY TYPE | V3 ch5 | none |  | No generic category type; per-domain ProductCategoryType |
| ENTITY CATEGORY TYPE ROLLUP | V3 ch5 | none |  | Only parentTypeId on type tables; no rollup record |
| ENTITY CATEGORY TYPE ROLLUP TYPE | V3 ch5 | none |  | No such record |
| ENTITY CATEGORY TYPE SCHEME | V3 ch5 | none |  | No category scheme record |
| ENTITY RULE | V3 ch8 | none |  | No generic rule; domain rules only, e.g. ProductPriceRule, ProductPromoRule |
| ENTITY RULE FACTOR | V3 ch8 | none |  | No generic factor; domain conditions only, e.g. ProductPriceCond |
| ENTITY RULE OUTCOME | V3 ch8 | none |  | No generic outcome; domain actions only, e.g. ProductPriceAction |
| ENTITY RULE TYPE | V3 ch8 | none |  | No generic rule type record |
| ENTITY STATUS | V3 ch6 | none |  | No generic status history; per-entity tables like OrderStatus |
| ENTITY STATUS TYPE | V3 ch6 | entity | `StatusType` | StatusType groups StatusItem values per entity, e.g. ORDER_STATUS |
| ENTITY TYPE | V3 ch4 | none |  | Per-entity *Type tables with parentTypeId; no generic type |
| EQUIPMENT | V1 ch6 | type | `FixedAsset.fixedAssetTypeId` | Fixed asset type EQUIPMENT |
| ESTIMATED LABOR COST |  | type | `CostComponent.costComponentTypeId` | Cost component type EST_STD_LABOR_COST |
| ESTIMATED MATERIALS COST | V1 ch3 | type | `CostComponent.costComponentTypeId` | Cost component type EST_STD_MAT_COST |
| ESTIMATED OTHER COSTS | V1 ch3 | type | `CostComponent.costComponentTypeId` | Cost component type EST_STD_OTHER_COST |
| ESTIMATED PRODUCT COST | V1 ch3 | entity | `CostComponent` | Product or feature cost by type, dated |
| EVENT TYPE | V3 ch8 | none |  | No business event type record for rules |
| EVENT TYPE RULE | V3 ch8 | none |  | No event-type rule record |
| EVENT TYPE RULE FACTOR | V3 ch8 | none |  | No event-type rule record |
| EVENT TYPE RULE OUTCOME | V3 ch8 | none |  | No event-type rule record |
| EVENT TYPE RULE TYPE | V3 ch8 | none |  | No event-type rule record |
| EXPORT DOCUMENTATION | V1 ch5 | type | `Document.documentTypeId` | Document type EXPORT_DOCUMENTATION; ShippingDocument links shipment |
| EXTERNAL ACCTG TRANS | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | Transaction type EXTERNAL_ACCTG_TRANS |
| FACE TO FACE COMMUNICATION | V1 ch9 | type | `CommunicationEvent.communicationEventTypeId` | Type FACE_TO_FACE_COMMUNI |
| FACILITY | V1 ch2; V3 ch1,7 | entity | `Facility` | Direct match |
| FACILITY CONTACT MECHANISM | V1 ch2; V3 ch7 | entity | `FacilityContactMech` | Direct match |
| FACILITY ROLE | V1 ch2 | entity | `FacilityParty` | Party plays roleTypeId at facility, dated |
| FACILITY ROLE TYPE | V1 ch2 | entity | `RoleType` | Shared RoleType, used by FacilityParty.roleTypeId |
| FACILITY TYPE | V1 ch2 | entity | `FacilityType` | Direct match |
| FACTOR VALUE TYPE | V3 ch8,9 | none |  | No generic factor; domain operatorEnumId on ProductPriceCond is closest |
| FAMILY | V1 ch2; V3 ch1 | type | `Party.partyTypeId` | Party type FAMILY under INFORMAL_GROUP |
| FAMILY MEMBER | V1 ch2 | type | `PartyRole.roleTypeId` | Role FAMILY_MEMBER |
| FAX COMMUNICATION | V1 ch2 | type | `CommunicationEvent.communicationEventTypeId` | Type FAX_COMMUNICATION |
| FEATURE INTERACTION DEPENDENCY | V1 ch3 | type | `ProductFeatureIactn.productFeatureIactnTypeId` | Interaction type FEATURE_IACTN_DEPEND |
| FEATURE INTERACTION INCOMPATIBILITY | V1 ch3 | type | `ProductFeatureIactn.productFeatureIactnTypeId` | Interaction type FEATURE_IACTN_INCOMP |
| FEE | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId` | Adjustment type FEE |
| FINANCIAL ACCOUNT | V1 ch7 | entity | `FinAccount` | Direct match |
| FINANCIAL ACCOUNT ADJUSTMENT | V1 ch7 | type | `FinAccountTrans.finAccountTransTypeId` | Transaction type ADJUSTMENT |
| FINANCIAL ACCOUNT ROLE | V1 ch7 | entity | `FinAccountRole` | Direct match |
| FINANCIAL ACCOUNT ROLE TYPE | V1 ch7 | entity | `RoleType` | Shared RoleType, used by FinAccountRole.roleTypeId |
| FINANCIAL ACCOUNT TRANSACTION | V1 ch7 | entity | `FinAccountTrans` | Direct match |
| FINANCIAL ACCOUNT TYPE | V1 ch7 | entity | `FinAccountType` | Direct match |
| FINANCIAL TERM | V1 ch4 | type | `AgreementTerm.termTypeId` | Term type FINANCIAL_TERM; also on OrderTerm, InvoiceTerm |
| FINISHED GOOD | V1 ch3 | type | `Product.productTypeId` | Product type FINISHED_GOOD |
| FIXED ASSET | V1 ch5 | entity | `FixedAsset` | Direct match |
| FIXED ASSET DEPRECIATION METHOD | V1 ch8 | entity | `FixedAssetDepMethod` | Links asset to depreciation formula, dated |
| FIXED ASSET TYPE | V1 ch6 | entity | `FixedAssetType` | Direct match |
| FLOOR | V1 ch2 | type | `Facility.facilityTypeId` | Facility type FLOOR |
| GENERAL LEDGER ACCOUNT | V1 ch8 | entity | `GlAccount` | Direct match |
| GENERAL LEDGER ACCOUNT TYPE | V1 ch8 | entity | `GlAccountType` | Direct match |
| GENERIC CONTEXTUAL ROLE | V3 ch3 | none |  | No generic role record; per-entity role tables with RoleType |
| GEOGRAPHIC BOUNDARY | V1 ch2; V3 ch7,8,9 | entity | `Geo` | Framework Geo |
| GEOGRAPHIC BOUNDARY ASSOCIATION | V1 ch2; V3 ch7,9 | entity | `GeoAssoc` | Framework GeoAssoc |
| GEOGRAPHIC BOUNDARY ASSOCIATION TYPE | V3 ch7,9 | entity | `GeoAssocType` | Framework GeoAssocType |
| GEOGRAPHIC BOUNDARY TYPE | V1 ch2; V3 ch7,9 | entity | `GeoType` | Framework GeoType |
| GL BUDGET XREF | V1 ch8 | entity | `GlBudgetXref` | Direct match |
| GOOD | V1 ch3 | type | `Product.productTypeId` | Product type GOOD |
| GOOD IDENTIFICATION | V1 ch3 | entity | `GoodIdentification` | Direct match |
| GOVERNMENT AGENCY | V1 ch2; V3 ch1 | type | `Party.partyTypeId` | Party type GOVERNMENT_AGENCY; role GOV_AGENCY also seeded |
| HARDWARE | V3 ch5 | none | (`Product.productTypeId`) | record exists, no value seeded; no HARDWARE product type |
| HARDWARE FEATURE | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | Feature type HARDWARE_FEATURE |
| HAZARDOUS MATERIALS DOCUMENT | V1 ch5 | type | `Document.documentTypeId` | Document type HAZ_MAT_DOCUMENT |
| HOUSEHOLD | V1 ch2 | type | `PartyRole.roleTypeId` | Role HOUSEHOLD under ORGANIZATION_ROLE |
| IDENTIFICATION TYPE | V1 ch3 | entity | `GoodIdentificationType` | Direct match |
| INCENTIVE | V1 ch4 | type | `AgreementTerm.termTypeId` | Term type INCENTIVE |
| INCOME CLASSIFICATION | V1 ch2 | type | `PartyClassificationGroup.partyClassificationTypeId` | Type INCOME_CLASSIFICATIO; PartyClassification links party |
| INCOMING SHIPMENT | V1 ch5 | type | `Shipment.shipmentTypeId` | Shipment type INCOMING_SHIPMENT |
| INDUSTRY CLASSIFICATION | V1 ch2 | type | `PartyClassificationGroup.partyClassificationTypeId` | Type INDUSTRY_CLASSIFICAT; PartyClassification links party |
| INDUSTRY TYPE | V3 ch9 | type | `PartyClassificationGroup.partyClassificationTypeId` | Groups of type INDUSTRY_CLASSIFICAT hold industries; none seeded |
| INFORMAL ORGANIZATION | V1 ch2; V3 ch1 | type | `Party.partyTypeId` | Party type INFORMAL_GROUP |
| INQUIRY | V1 ch2 | type | `CommunicationEventPurpose.communicationEventPrpTypId` | Purpose type INQUIRY |
| INTERNAL ACCTG TRANS | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | Transaction type INTERNAL_ACCTG_TRANS |
| INTERNAL ORGANIZATION | V1 ch2 | type | `PartyRole.roleTypeId` | Role INTERNAL_ORGANIZATIO |
| INTERNAL REQUIREMENT | V1 ch4 | type | `Requirement.requirementTypeId` | Requirement type INTERNAL_REQUIREMENT |
| INVENTORY ITEM | V1 ch3; V3 ch1 | entity | `InventoryItem` | Direct match |
| INVENTORY ITEM STATUS TYPE | V1 ch3 | type | `StatusItem.statusTypeId` | Status type INVENTORY_ITEM_STTS and its children |
| INVENTORY ITEM VARIANCE | V1 ch3 | entity | `InventoryItemVariance` | Direct match |
| INVESTMENT ACCOUNT | V1 ch7 | type | `FinAccount.finAccountTypeId` | Account type INVESTMENT_ACCOUNT |
| INVOICE | V1 ch2 | entity | `Invoice` | Direct match |
| INVOICE ITEM | V1 ch7 | entity | `InvoiceItem` | Direct match |
| INVOICE ITEM TYPE | V1 ch7 | entity | `InvoiceItemType` | Direct match |
| INVOICE ROLE | V1 ch2 | entity | `InvoiceRole` | Direct match |
| INVOICE ROLE TYPE | V1 ch2 | entity | `RoleType` | Shared RoleType, used by InvoiceRole.roleTypeId |
| INVOICE STATUS | V1 ch7 | entity | `InvoiceStatus` | Direct match |
| INVOICE STATUS TYPE | V1 ch7 | type | `StatusItem.statusTypeId` | Status type INVOICE_STATUS |
| INVOICE TERM | V1 ch7 | entity | `InvoiceTerm` | Direct match |
| ISBN | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId` | Identification type ISBN |
| ITEM ISSUANCE | V1 ch5 | entity | `ItemIssuance` | Direct match |
| ITEM ISSUANCE ROLE | V1 ch5 | entity | `ItemIssuanceRole` | Direct match |
| ITEM ISSUANCE ROLE TYPE | V1 ch5 | entity | `RoleType` | Shared RoleType, used by ItemIssuanceRole.roleTypeId |
| ITEM VARIANCE ACCTG TRANS | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | Transaction type ITEM_VARIANCE |
| LEGAL ORGANIZATION | V1 ch2; V3 ch1 | type | `Party.partyTypeId` | Party type LEGAL_ORGANIZATION |
| LEGAL TERM | V1 ch4 | type | `AgreementTerm.termTypeId` | Term type LEGAL_TERM |
| LETTER CORRESPONDENCE | V1 ch2 | type | `CommunicationEvent.communicationEventTypeId` | Type LETTER_CORRESPONDENC |
| LOT | V1 ch3 | entity | `Lot` | Direct match |
| MAINTENANCE | V1 ch6 | type | `WorkEffort.workEffortPurposeTypeId` | Purpose type WEPT_MAINTENANCE |
| MANAGER | V1 ch9 | type | `PartyRole.roleTypeId` | Role MANAGER under EMPLOYEE |
| MANIFEST | V1 ch5 | type | `Document.documentTypeId` | Document type MANIFEST |
| MANUFACTURER ID NO | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId` | Identification type MANUFACTURER_ID_NO |
| MANUFACTURER SUGGESTED PRICE | V1 ch3 | type | `ProductPrice.productPriceTypeId` | LIST_PRICE serves as suggested retail price; approximate |
| MARKET INTEREST | V1 ch3 | entity | `MarketInterest` | Category interest of a party classification group |
| MARKETING PACKAGE | V1 ch3 | type | `Product.productTypeId` | Product type MARKETING_PKG and children |
| MATCHING RULE | V3 ch9 | none |  | No record matching rule record |
| MEETING | V1 ch2 | type | `CommunicationEventPurpose.communicationEventPrpTypId` | Purpose type MEETING |
| MINORITY CLASSIFICATION | V1 ch2 | type | `PartyClassificationGroup.partyClassificationTypeId` | Type MINORITY_CLASSIFICAT |
| MISCELLANEOUS CHARGE | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId` | Adjustment type MISCELLANEOUS_CHARGE |
| NON SERIALIZED INVENTORY ITEM | V1 ch3 | type | `InventoryItem.inventoryItemTypeId` | Type NON_SERIAL_INV_ITEM |
| NOTE | V1 ch2 | type | `AcctgTrans.acctgTransTypeId` | UDM NOTE is an obligation; transaction type NOTE |
| OBLIGATION ACCTG TRANS | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | Transaction type OBLIGATION_ACCTG_TRA |
| OFFICE | V1 ch2 | type | `Facility.facilityTypeId` | Facility type OFFICE |
| ONE TIME CHARGE | V1 ch3 | type | `ProductPrice.productPricePurposeId` | Price purpose PURCHASE, Purchase/Initial |
| OPERATING BUDGET | V1 ch8 | type | `Budget.budgetTypeId` | Budget type OPERATING_BUDGET |
| OPTIONAL FEATURE | V1 ch3 | type | `ProductFeatureAppl.productFeatureApplTypeId` | Application type OPTIONAL_FEATURE |
| ORDER | V1 ch2; V3 ch1,6,7,8,9 | entity | `OrderHeader` | OFBiz name for order |
| ORDER ADJUSTMENT | V1 ch4 | entity | `OrderAdjustment` | Direct match |
| ORDER ADJUSTMENT TYPE | V1 ch4 | entity | `OrderAdjustmentType` | Direct match |
| ORDER CONTACT MECHANISM | V1 ch4; V3 ch7,9 | entity | `OrderContactMech` | Direct match |
| ORDER ELECTRONIC ADDRESS | V3 ch7 | type | `OrderContactMech.contactMechPurposeTypeId` | Purpose ORDER_EMAIL |
| ORDER FACT | V3 ch9 | none |  | No fact entities in trunk applications |
| ORDER ITEM | V1 ch4; V3 ch1,8,9 | entity | `OrderItem` | Direct match |
| ORDER ITEM (FACT) | V3 ch9 | none |  | No fact entities in trunk applications |
| ORDER ITEM ASSOCIATION | V1 ch4 | entity | `OrderItemAssoc` | Direct match |
| ORDER ITEM BILLING | V1 ch7 | entity | `OrderItemBilling` | Direct match |
| ORDER ITEM CONTACT MECHANISM | V1 ch4 | entity | `OrderItemContactMech` | Direct match |
| ORDER ITEM ROLE | V1 ch4 | entity | `OrderItemRole` | Direct match |
| ORDER ITEM ROLE TYPE | V1 ch4 | entity | `RoleType` | Shared RoleType, used by OrderItemRole.roleTypeId |
| ORDER POSTAL ADDRESS | V3 ch7 | type | `OrderContactMech.contactMechPurposeTypeId` | Purpose SHIPPING_LOCATION or BILLING_LOCATION |
| ORDER REQUIREMENT COMMITMENT | V1 ch4 | entity | `OrderRequirementCommitment` | Direct match |
| ORDER ROLE | V1 ch2; V3 ch1,9 | entity | `OrderRole` | Direct match |
| ORDER ROLE TYPE | V1 ch2; V3 ch9 | entity | `RoleType` | Shared RoleType, used by OrderRole.roleTypeId |
| ORDER SHIPMENT | V1 ch5 | entity | `OrderShipment` | Direct match |
| ORDER STATUS | V1 ch2; V3 ch6 | entity | `OrderStatus` | Direct match |
| ORDER STATUS TYPE | V1 ch4; V3 ch6 | type | `StatusItem.statusTypeId` | Status type ORDER_STATUS |
| ORDER TELECOMMUNICATIONS NUMBER | V3 ch7 | type | `OrderContactMech.contactMechPurposeTypeId` | Purpose PHONE_SHIPPING or PHONE_BILLING |
| ORDER TERM | V1 ch4 | entity | `OrderTerm` | Direct match |
| ORDER VALUE | V1 ch3; V3 ch8 | type | `ProductPromoCond.inputParamEnumId` | Promo condition on order total; no price-rule range |
| ORGANIZATION | V1 ch2; V3 ch1,2,3,8,9 | entity | `PartyGroup` | OFBiz name for organization |
| ORGANIZATION CLASSIFICATION | V1 ch2 | type | `PartyClassificationGroup.partyClassificationTypeId` | Type ORGANIZATION_CLASSIF |
| ORGANIZATION GL ACCOUNT | V1 ch8 | entity | `GlAccountOrganization` | GL account used by an organization, dated |
| ORGANIZATION PARTY CONTACT RELATIONSHIP | V1 app A | type | `PartyRelationship.partyRelationshipTypeId` | Relationship type CONTACT_REL |
| ORGANIZATION ROLE | V1 ch2; V3 ch2 | type | `PartyRole.roleTypeId` | Roles under ORGANIZATION_ROLE parent |
| ORGANIZATION ROLLUP | V1 ch2 | type | `PartyRelationship.partyRelationshipTypeId` | Relationship type GROUP_ROLLUP |
| ORGANIZATION TYPE | V3 ch1 | entity | `PartyType` | Org kinds are PartyType children of PARTY_GROUP |
| ORGANIZATION UNIT | V1 ch2 | type | `PartyRole.roleTypeId` | Role ORGANIZATION_UNIT |
| OTHER AGREEMENT | V1 ch4 | type | `Agreement.agreementTypeId` | Agreement type OTHER_AGREEMENT |
| OTHER AGREEMENT TERM | V1 ch4 | type | `AgreementTerm.termTypeId` | Term type OTHER_TERM |
| OTHER FEATURE | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | Feature type OTHER_FEATURE |
| OTHER FIXED ASSET | V1 ch6 | type | `FixedAsset.fixedAssetTypeId` | Fixed asset type OTHER_FIXED_ASSET |
| OTHER ID | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId` | Identification type OTHER_ID |
| OTHER INFORMAL ORGANIZATION | V1 ch2 | none | (`Party.partyTypeId`) | record exists, no value seeded; only FAMILY, TEAM |
| OTHER INTERNAL ACCTG TRANSACTION | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | Value OTHER_INTERNAL, child of INTERNAL_ACCTG_TRANS. |
| OTHER OBLIGATION | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | Value OTHER_OBLIGATION, child of OBLIGATION_ACCTG_TRA. |
| OTHER ORGANIZATION UNIT | V1 ch2 | type | `PartyRole.roleTypeId` | Value OTHER_ORGANIZATION_U under ORGANIZATION_UNIT. |
| OTHER QUOTE | V1 ch4 | type | `Quote.quoteTypeId` | Value OTHER_QUOTE. |
| OTHER SHIPPING DOCUMENTS | V1 app A | type | `Document.documentTypeId` | Value OTHER_SHIP_DOCUMENT; ShippingDocument links it to a shipment. |
| OUTCOME VALUE TYPE | V3 ch8,9 | none |  | No generic business-rule outcome entities in trunk. |
| OUTGOING SHIPMENT | V1 ch5 | type | `Shipment.shipmentTypeId` | Value OUTGOING_SHIPMENT. |
| PACKAGING CONTENT | V1 ch5 | entity | `ShipmentPackageContent` | Shipment item quantity inside a package. |
| PACKAGING SLIP | V1 ch5 | type | `Document.documentTypeId` | Value PACKAGING_SLIP; ShippingDocument links it to a shipment. |
| PARENT COMPANY | V3 ch9 | type | `PartyRole.roleTypeId` | Value PARENT_ORGANIZATION; vol3 makes it a separate entity. |
| PARENT COMPANY STATUS TYPE | V3 ch9 | none | (`PartyRole`) | No status on a party role; PartyStatus is per party. |
| PARENT ORGANIZATION | V1 ch2 | type | `PartyRole.roleTypeId` | Value PARENT_ORGANIZATION. |
| PART | V1 ch3 | type | `Product.productTypeId` | Trunk merges part into Product; GOOD parents RAW_MATERIAL, SUBASSEMBLY. |
| PARTNER | V1 ch2; V3 ch2,9 | type | `PartyRole.roleTypeId` | Value PARTNER. |
| PARTNERSHIP | V1 ch2 | type | `PartyRelationship.partyRelationshipTypeId` | Value PARTNERSHIP. |
| PARTY | V1 ch2; V3 ch1,2,3,7,8,9 | entity | `Party` | Direct match. |
| PARTY ASSET ASSIGNMENT STATUS TYPE | V1 app A | none | (`PartyFixedAssetAssignment.statusId`) | StatusType PARTY_ASSET_STATUS seeded; no StatusItem values. |
| PARTY BENEFIT | V1 ch9 | entity | `PartyBenefit` | Direct match. |
| PARTY CLASSIFICATION | V1 ch2 | entity | `PartyClassification` | Party in classification group, dated. |
| PARTY CONTACT MECHANISM | V1 ch2; V3 ch1,7,9 | entity | `PartyContactMech` | Direct match. |
| PARTY CONTACT MECHANISM PURPOSE | V1 ch2 | entity | `PartyContactMechPurpose` | Direct match. |
| PARTY ELECTRONIC ADDRESS | V3 ch7,9 | entity | `PartyContactMech` | Generic link to an EMAIL_ADDRESS or ELECTRONIC_ADDRESS contact mech. |
| PARTY FIXED ASSET ASSIGNMENT | V1 ch6 | entity | `PartyFixedAssetAssignment` | Direct match. |
| PARTY POSTAL ADDRESS | V1 ch2; V3 ch7,9 | entity | `PartyContactMech` | Generic link to a PostalAddress contact mech. |
| PARTY QUALIFICATION | V1 ch9 | entity | `PartyQual` | Party qualification with type, dates, verify status. |
| PARTY RATE | V1 ch6 | entity | `PartyRate` | Direct match. |
| PARTY RELATIONSHIP | V1 ch2; V3 ch9 | entity | `PartyRelationship` | Direct match. |
| PARTY RELATIONSHIP RULE | V3 ch9 | none | (`PartyRelationshipType`) | PartyRelationshipType holds only valid role pair; no exclusion rules. |
| PARTY RELATIONSHIP STATUS TYPE | V1 ch2 | type | `StatusItem.statusTypeId` | StatusItem values of PARTY_REL_STATUS; PartyRelationship.statusId. |
| PARTY RELATIONSHIP TYPE | V1 ch2; V3 ch9 | entity | `PartyRelationshipType` | Direct match. |
| PARTY ROLE | V1 ch2; V3 ch2,3,5,9 | entity | `PartyRole` | Direct match. |
| PARTY ROLE CATEGORY | V3 ch9 | entity | `PartyClassificationGroup` | Categorizes Party, not PartyRole; closest fit. |
| PARTY ROLE CATEGORY CLASSIFICATION | V3 ch9 | entity | `PartyClassification` | Classifies Party, not PartyRole. |
| PARTY ROLE CATEGORY ROLLUP | V3 ch9 | field | `PartyClassificationGroup.parentGroupId` | Single parent field; no rollup entity. |
| PARTY ROLE CATEGORY ROLLUP TYPE | V3 ch9 | none | (`PartyClassificationGroup.parentGroupId`) | Rollup is one parent field; no rollup types. |
| PARTY ROLE CATEGORY TYPE | V3 ch9 | entity | `PartyClassificationType` | Type of classification group. |
| PARTY ROLE CATEGORY TYPE ROLLUP | V3 ch9 | field | `PartyClassificationType.parentTypeId` | Single parent type field. |
| PARTY ROLE CATEGORY TYPE ROLLUP TYPE | V3 ch9 | none | (`PartyClassificationType.parentTypeId`) | No rollup types for classification types. |
| PARTY ROLE CATEGORY TYPE SCHEME | V3 ch9 | none |  | No classification scheme entity. |
| PARTY ROLE STATUS | V3 ch9 | none | (`PartyRole`) | PartyRole has no status; PartyStatus is per party. |
| PARTY ROLE TYPE | V1 ch2 | entity | `RoleType` | OFBiz RoleType. |
| PARTY SKILL | V1 ch6 | entity | `PartySkill` | Direct match. |
| PARTY TELECOMMUNICATIONS NUMBER | V3 ch7,9 | entity | `PartyContactMech` | Generic link to a TelecomNumber contact mech. |
| PARTY TYPE | V1 ch2 | entity | `PartyType` | PERSON, PARTY_GROUP and subtypes seeded. |
| PAY CHECK | V1 app A | type | `Payment.paymentTypeId` | Value PAY_CHECK, child of DISBURSEMENT. |
| PAY GRADE | V1 ch9 | entity | `PayGrade` | Direct match. |
| PAY HISTORY | V1 ch9 | entity | `PayHistory` | Direct match. |
| PAYMENT | V1 ch4 | entity | `Payment` | Direct match. |
| PAYMENT ACCTG TRANS | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | Value PAYMENT_ACCTG_TRANS; AcctgTrans.paymentId links payment. |
| PAYMENT APPLICATION | V1 ch7 | entity | `PaymentApplication` | Direct match. |
| PAYMENT BUDGET ALLOCATION | V1 ch8 | entity | `PaymentBudgetAllocation` | Direct match. |
| PAYMENT METHOD TYPE | V1 ch7 | entity | `PaymentMethodType` | Direct match. |
| PAYROLL PREFERENCE | V1 ch9 | entity | `PayrollPreference` | Direct match. |
| PERF REVIEW ITEM TYPE | V1 ch9 | entity | `PerfReviewItemType` | Direct match. |
| PERFORMANCE NOTE | V1 ch9 | entity | `PerformanceNote` | Direct match. |
| PERFORMANCE REVIEW ITEM | V1 ch9 | entity | `PerfReviewItem` | Direct match. |
| PERIOD TYPE | V1 ch8 | entity | `PeriodType` | Direct match. |
| PERSON | V1 ch2; V3 ch2,3,8,9 | entity | `Person` | Direct match. |
| PERSON CLASSIFICATION | V1 ch2 | type | `PartyClassificationGroup.partyClassificationTypeId` | Group typed PERSON_CLASSIFICATIO; PartyClassification links person. |
| PERSON ROLE | V1 ch2; V3 ch2 | type | `PartyRole.roleTypeId` | Value PERSON_ROLE. |
| PERSON TRAINING | V1 ch9 | entity | `PersonTraining` | Direct match. |
| PHASE | V1 ch2; V3 ch4 | type | `WorkEffort.workEffortTypeId` | Value PHASE (Project Phase). |
| PHONE COMMUNICATION | V1 ch2 | type | `CommunicationEvent.communicationEventTypeId` | Value PHONE_COMMUNICATION. |
| PHONE NUMBER | V3 ch1 | entity | `TelecomNumber` | Contact mech subtype for phone numbers. |
| PICKLIST | V1 ch5 | entity | `Picklist` | Direct match. |
| PICKLIST ITEM | V1 ch5 | entity | `PicklistItem` | Direct match; sits under PicklistBin. |
| PLANT | V1 ch2 | type | `Facility.facilityTypeId` | Value PLANT. |
| PORT CHARGES DOCUMENT | V1 ch5 | type | `Document.documentTypeId` | Value PORT_CHARGE_DOCUMENT. |
| POSITION | V1 ch6 | entity | `EmplPosition` | Direct match. |
| POSITION CLASSIFICATION TYPE | V1 ch9 | entity | `EmplPositionClassType` | Entity exists; no values seeded. |
| POSITION FULFILLMENT | V1 ch9 | entity | `EmplPositionFulfillment` | Direct match. |
| POSITION REPORTING STRUCTURE | V1 ch9 | entity | `EmplPositionReportingStruct` | Direct match. |
| POSITION RESPONSIBILITY | V1 ch9 | entity | `EmplPositionResponsibility` | Direct match. |
| POSITION STATUS TYPE | V1 ch9 | type | `StatusItem.statusTypeId` | StatusItem values of EMPL_POSITION_STATUS; EmplPosition.statusId. |
| POSITION TYPE | V1 ch6 | entity | `EmplPositionType` | Direct match. |
| POSITION TYPE CLASS | V1 ch9 | entity | `EmplPositionTypeClass` | Direct match. |
| POSTAL ADDRESS | V1 ch2; V3 ch1,7,9 | entity | `PostalAddress` | Direct match. |
| POSTAL ADDRESS BOUNDARY | V1 ch2; V3 ch7,9 | entity | `PostalAddressBoundary` | Direct match: address to Geo. |
| POSTAL ADDRESS PART | V3 ch7,9 | field | `PostalAddress.address1` | Parts are fixed columns: address1, address2, houseNumber, city. |
| POSTAL ADDRESS PART TYPE | V3 ch7,9 | none | (`PostalAddress`) | Address parts are fixed columns; no part types. |
| POSTAL CODE | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeId` | Value POSTAL_CODE; PostalAddress.postalCodeGeoId points here. |
| PREFECTURE | V3 ch7,9 | none | (`Geo.geoTypeId`) | record exists, no value seeded; no PREFECTURE geo type. |
| PREFERENCE TYPE | V1 ch3 | entity | `SupplierPrefOrder` | Via SupplierProduct.supplierPrefOrderId; main and alternate seeded. |
| PRICE COMPONENT | V1 ch3 | entity | `ProductPrice` | OFBiz ProductPrice. |
| PRICE COMPONENT RULE | V3 ch8 | entity | `ProductPriceRule` | Price rule with conditions and actions. |
| PRICE COMPONENT RULE FACTOR | V3 ch8 | entity | `ProductPriceCond` | Rule condition: input parameter, operator, value. |
| PRICE COMPONENT RULE TYPE | V3 ch8 | none | (`ProductPriceRule`) | ProductPriceRule has no type field; only isSale flag. |
| PRIORITY TYPE | V1 ch2 | entity | `PriorityType` | Entity exists; no values seeded. |
| PRODUCT | V1 ch3; V3 ch5,8,9 | entity | `Product` | Direct match. |
| PRODUCT AGREEMENT | V1 ch4 | type | `Agreement.agreementTypeId` | Value PRODUCT_AGREEMENT. |
| PRODUCT ASSOCIATION | V1 ch3 | entity | `ProductAssoc` | Direct match. |
| PRODUCT CATEGORY | V1 ch3; V3 ch5,8,9 | entity | `ProductCategory` | Direct match. |
| PRODUCT CATEGORY CLASSIFICATION | V1 ch3; V3 ch5,9 | entity | `ProductCategoryMember` | Product in category, dated. |
| PRODUCT CATEGORY ROLLUP | V1 ch3; V3 ch5 | entity | `ProductCategoryRollup` | Direct match. |
| PRODUCT CATEGORY ROLLUP TYPE | V3 ch5 | none | (`ProductCategoryRollup`) | ProductCategoryRollup has no type field. |
| PRODUCT CATEGORY TYPE | V3 ch5,8,9 | entity | `ProductCategoryType` | Direct match. |
| PRODUCT CATEGORY TYPE ROLLUP | V3 ch5 | field | `ProductCategoryType.parentTypeId` | Single parent type field. |
| PRODUCT CATEGORY TYPE ROLLUP TYPE | V3 ch5 | none | (`ProductCategoryType.parentTypeId`) | No rollup types for category types. |
| PRODUCT CATEGORY TYPE SCHEME | V3 ch5 | none |  | No category scheme entity. |
| PRODUCT COMPLEMENT | V1 ch3 | type | `ProductAssoc.productAssocTypeId` | Value PRODUCT_COMPLEMENT. |
| PRODUCT COMPONENT | V1 ch3 | type | `ProductAssoc.productAssocTypeId` | Value PRODUCT_COMPONENT. |
| PRODUCT FAMILY | V3 ch5 | none | (`ProductCategory.productCategoryTypeId`) | record exists, no value seeded; no family category type. |
| PRODUCT FEATURE | V1 ch3; V3 ch8 | entity | `ProductFeature` | Direct match. |
| PRODUCT FEATURE APPLICABILITY | V1 ch3 | entity | `ProductFeatureAppl` | Direct match. |
| PRODUCT FEATURE CATEGORY | V1 ch3 | entity | `ProductFeatureCategory` | Direct match. |
| PRODUCT FEATURE INTERACTION | V1 ch3 | entity | `ProductFeatureIactn` | Types FEATURE_IACTN_INCOMP and FEATURE_IACTN_DEPEND seeded. |
| PRODUCT INCOMPATABILITY | V1 app A | type | `ProductAssoc.productAssocTypeId` | Value PRODUCT_INCOMPATABLE. |
| PRODUCT INDUSTRY CATEGORIZATION | V1 ch3 | type | `ProductCategory.productCategoryTypeId` | Value INDUSTRY_CATEGORY; ProductCategoryMember links product. |
| PRODUCT LINE | V3 ch5 | none | (`ProductCategory.productCategoryTypeId`) | record exists, no value seeded; no product line category type. |
| PRODUCT MATERIALS CATEGORIZATION | V1 ch3 | type | `ProductCategory.productCategoryTypeId` | Value MATERIALS_CATEGORY; ProductCategoryMember links product. |
| PRODUCT OBSOLESCENCE | V1 ch3 | type | `ProductAssoc.productAssocTypeId` | Value PRODUCT_OBSOLESCENCE. |
| PRODUCT ORDER ITEM | V1 ch4 | type | `OrderItem.orderItemTypeId` | Value PRODUCT_ORDER_ITEM; trunk ProductOrderItem is an engagement link. |
| PRODUCT PRODUCT LINE CLASSIFICATION | V3 ch5 | none | (`ProductCategoryMember`) | No product line category type; ProductCategoryMember would carry it. |
| PRODUCT QUALITY | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | Value PRODUCT_QUALITY. |
| PRODUCT QUOTE | V1 ch4 | type | `Quote.quoteTypeId` | Value PRODUCT_QUOTE. |
| PRODUCT REQUIREMENT | V1 ch4 | type | `Requirement.requirementTypeId` | Value PRODUCT_REQUIREMENT. |
| PRODUCT SUBSTITUTE | V1 ch3 | type | `ProductAssoc.productAssocTypeId` | Value PRODUCT_SUBSTITUTE. |
| PRODUCT TYPE | V3 ch5 | entity | `ProductType` | Direct match. |
| PRODUCT USAGE CATEGORIZATION | V1 ch3 | type | `ProductCategory.productCategoryTypeId` | Value USAGE_CATEGORY; ProductCategoryMember links product. |
| PRODUCTION RUN | V1 ch6 | type | `WorkEffort.workEffortTypeId` | Value PROD_ORDER_HEADER (Production Run Header). |
| PROGRAM | V1 ch2 | type | `WorkEffort.workEffortTypeId` | Value PROGRAM. |
| PROJECT | V1 ch2; V3 ch3,4 | type | `WorkEffort.workEffortTypeId` | Value PROJECT. |
| PROJECT LEAD | V3 ch3 | none | (`WorkEffortPartyAssignment.roleTypeId`) | record exists, no value seeded; LEAD role is a sales lead. |
| PROJECT ROLE | V3 ch3 | entity | `WorkEffortPartyAssignment` | Party in a role on a work effort, dated. |
| PROJECT SPONSOR | V3 ch3 | type | `WorkEffortPartyAssignment.roleTypeId` | Generic role SPONSOR on the project work effort. |
| PROJECT WORKER | V3 ch3 | type | `WorkEffortPartyAssignment.roleTypeId` | Generic role WORKER on the project work effort. |
| PROPERTY | V1 ch6 | type | `FixedAsset.fixedAssetTypeId` | Value PROPERTY. |
| PROPOSAL | V1 ch4 | type | `Quote.quoteTypeId` | Value PROPOSAL. |
| PROSPECT | V1 ch2 | type | `PartyRole.roleTypeId` | Value PROSPECT. |
| PROVINCE | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeId` | Value PROVINCE. |
| PURCHASE AGREEMENT | V1 ch4 | type | `Agreement.agreementTypeId` | Value PURCHASE_AGREEMENT. |
| PURCHASE INVOICE | V1 ch7 | type | `Invoice.invoiceTypeId` | Value PURCHASE_INVOICE. |
| PURCHASE INVOICE ITEM | V1 ch7 | type | `InvoiceItem.invoiceItemTypeId` | Values PINV_* such as PINV_PROD_ITEM. |
| PURCHASE ORDER | V1 ch4 | type | `OrderHeader.orderTypeId` | Value PURCHASE_ORDER. |
| PURCHASE ORDER ITEM | V1 ch4 | type | `OrderItem.OrderHeader.orderTypeId` | OrderItem under a header typed PURCHASE_ORDER. |
| PURCHASE RETURN | V1 ch5 | type | `Shipment.shipmentTypeId` | Value PURCHASE_RETURN. |
| PURCHASE SHIPMENT | V1 ch5 | type | `Shipment.shipmentTypeId` | Value PURCHASE_SHIPMENT. |
| QUALIFICATION TYPE | V1 ch9 | entity | `PartyQualType` | Degree, certification, experience seeded. |
| QUANTITY BREAK | V1 ch3; V3 ch8 | entity | `QuantityBreak` | Direct match. |
| QUOTE | V1 ch4 | entity | `Quote` | Direct match. |
| QUOTE ITEM | V1 ch4 | entity | `QuoteItem` | Direct match. |
| QUOTE ROLE | V1 ch4 | entity | `QuoteRole` | Direct match. |
| QUOTE ROLE TYPE | V1 ch4 | field | `QuoteRole.roleTypeId` | Generic RoleType; no quote-specific role list. |
| QUOTE TERM | V1 ch4 | entity | `QuoteTerm` | Direct match. |
| RATE TYPE | V1 ch6 | entity | `RateType` | Direct match. |
| RATING TYPE | V1 ch3 | entity | `SupplierRatingType` | Via SupplierProduct.supplierRatingTypeId; no values seeded. |
| RAW MATERIAL | V1 ch3 | type | `Product.productTypeId` | Value RAW_MATERIAL. |
| REASON | V1 ch3 | entity | `VarianceReason` | InventoryItemVariance.varianceReasonId points here; seeded. |
| RECEIPT | V1 ch5 | type | `Payment.paymentTypeId` | Payment subtype; value RECEIPT. |
| RECEIPT ACCTG TRANS | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | Value RECEIPT, child of PAYMENT_ACCTG_TRANS. |
| RECURRING CHARGE | V1 ch3 | type | `ProductPrice.productPricePurposeId` | Value RECURRING_CHARGE. |
| REGION | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeId` | Value REGION. |
| REGULATORY AGENCY | V1 ch2 | type | `PartyRole.roleTypeId` | Value REGULATORY_AGENCY. |
| REJECTION REASON | V1 ch5 | entity | `RejectionReason` | ShipmentReceipt.rejectionId points here; seeded. |
| REORDER GUIDELINE | V1 ch3 | entity | `ReorderGuideline` | Direct match. |
| REQUEST | V1 ch2 | entity | `CustRequest` | Customer request; RF_* types seeded. |
| REQUEST ITEM | V1 ch4 | entity | `CustRequestItem` | Direct match. |
| REQUEST ROLE | V1 ch4 | entity | `CustRequestParty` | Party in a role on a customer request |
| REQUEST ROLE TYPE | V1 ch4 | type | `CustRequestParty.roleTypeId` | REQUEST_ROLE family seeded: REQ_REQUESTER, REQ_TAKER, REQ_RESPOND |
| REQUIRED FEATURE | V1 ch3 | type | `ProductFeatureAppl.productFeatureApplTypeId` | Value REQUIRED_FEATURE |
| REQUIREMENT | V1 ch2 | entity | `Requirement` | Direct match |
| REQUIREMENT BUDGET ALLOCATION | V1 ch8 | entity | `RequirementBudgetAllocation` | Direct match |
| REQUIREMENT REQUEST | V1 ch4 | entity | `RequirementCustRequest` | Links requirement to customer request item |
| REQUIREMENT ROLE | V1 ch2 | entity | `RequirementRole` | Direct match |
| REQUIREMENT ROLE TYPE | V1 ch2 | entity | `RoleType` | Generic RoleType; no requirement-specific role family seeded |
| REQUIREMENT STATUS | V1 ch4 | entity | `RequirementStatus` | Status history row per change |
| REQUIREMENT STATUS TYPE | V1 ch4 | type | `StatusItem.statusTypeId` | Status items of type REQUIREMENT_STATUS |
| RESEARCH | V1 ch6 | type | `WorkEffort.workEffortPurposeTypeId` | Value WEPT_RESEARCH |
| RESPONDING PARTY | V1 ch4 | entity | `RespondingParty` | Direct match |
| RESPONSIBILITY TYPE | V1 ch9 | entity | `ResponsibilityType` | Direct match; values seeded |
| RESUME | V1 ch9 | entity | `PartyResume` | Direct match |
| RFI | V1 ch4 | type | `CustRequest.custRequestTypeId` | Value RF_INFO |
| RFP | V1 ch4 | type | `CustRequest.custRequestTypeId` | Value RF_PROPOSAL |
| RFQ | V1 ch4 | type | `CustRequest.custRequestTypeId` | Value RF_QUOTE; RF_PUR_QUOTE for purchasing |
| ROLE TYPE | V1 ch2; V3 ch1,2,3,8,9 | entity | `RoleType` | Direct match, hierarchy via parentTypeId |
| ROOM | V1 ch2 | type | `Facility.facilityTypeId` | Value ROOM |
| RULE FACTOR TYPE | V3 ch8,9 | field | `ProductPriceCond.inputParamEnumId` | Pricing rules only; no generic rule model |
| RULE FACTOR VALUE | V3 ch8,9 | field | `ProductPriceCond.condValue` | Pricing rules only; no generic rule model |
| RULE OUTCOME TYPE | V3 ch8,9 | field | `ProductPriceAction.productPriceActionTypeId` | Pricing rules only; no generic rule model |
| RULE OUTCOME VALUE | V3 ch8,9 | field | `ProductPriceAction.amount` | Pricing rules only; no generic rule model |
| SALARY STEP | V1 ch9 | entity | `SalaryStep` | Direct match |
| SALE TYPE | V1 ch3 | entity | `SaleType` | Entity exists; no values seeded |
| SALES ACCTG TRANS | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | Value SALES |
| SALES AGREEMENT | V1 ch4 | type | `Agreement.agreementTypeId` | Value SALES_AGREEMENT |
| SALES FOLLOW UP | V1 ch2 | type | `CommunicationEventPurpose.communicationEventPrpTypId` | Value SALES_FOLLOW_UP |
| SALES INVOICE | V1 ch7 | type | `Invoice.invoiceTypeId` | Value SALES_INVOICE |
| SALES INVOICE ITEM | V1 ch7 | entity | `InvoiceItem` | Item of an Invoice typed SALES_INVOICE |
| SALES ORDER | V1 ch4 | type | `OrderHeader.orderTypeId` | Value SALES_ORDER |
| SALES ORDER ITEM | V1 ch4 | entity | `OrderItem` | Item of an OrderHeader typed SALES_ORDER |
| SALES PERSON | V3 ch9 | type | `PartyRole.roleTypeId` | Value SALES_REP |
| SALES TAX | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId` | Value SALES_TAX |
| SALES TAX LOOKUP | V1 ch4 | entity | `TaxAuthorityRateProduct` | Tax rate by geo, product category, store |
| SALES TERRITORY | V1 ch2 | type | `Geo.geoTypeId` | Value SALES_TERRITORY |
| SELECTABLE FEATURE | V1 ch3 | type | `ProductFeatureAppl.productFeatureApplTypeId` | Value SELECTABLE_FEATURE |
| SEMINAR | V1 ch2 | type | `CommunicationEventPurpose.communicationEventPrpTypId` | Value SEMINAR |
| SERIALIZED INVENTORY ITEM | V1 ch3 | type | `InventoryItem.inventoryItemTypeId` | Value SERIALIZED_INV_ITEM |
| SERVICE | V1 ch2 | type | `Product.productTypeId` | Value SERVICE; vol1 ch2 tag looks like label split |
| SERVICE TERRITORY | V1 ch2 | type | `Geo.geoTypeId` | Value SERVICE_TERRITORY |
| SHAREHOLDER | V1 ch2 | type | `PartyRole.roleTypeId` | Value SHAREHOLDER |
| SHIP TO CUSTOMER | V1 ch2 | type | `PartyRole.roleTypeId` | Value SHIP_TO_CUSTOMER |
| SHIPMENT | V1 ch2; V3 ch1,6 | entity | `Shipment` | Direct match |
| SHIPMENT ITEM | V1 ch5 | entity | `ShipmentItem` | Direct match |
| SHIPMENT ITEM BILLING | V1 ch7 | entity | `ShipmentItemBilling` | Direct match |
| SHIPMENT ITEM FEATURE | V1 ch5 | entity | `ShipmentItemFeature` | Direct match |
| SHIPMENT METHOD TYPE | V1 ch5 | entity | `ShipmentMethodType` | Direct match |
| SHIPMENT PACKAGE | V1 ch5 | entity | `ShipmentPackage` | Direct match |
| SHIPMENT RECEIPT | V1 ch5 | entity | `ShipmentReceipt` | Direct match |
| SHIPMENT RECEIPT ROLE | V1 ch5 | entity | `ShipmentReceiptRole` | Direct match |
| SHIPMENT RECEIPT ROLE TYPE | V1 app A | entity | `RoleType` | Generic RoleType; RECEIVER seeded, no receipt role family |
| SHIPMENT ROUTE SEGMENT | V1 ch5 | entity | `ShipmentRouteSegment` | Direct match |
| SHIPMENT STATUS | V1 ch2 | entity | `ShipmentStatus` | Status history row per change |
| SHIPMENT STATUS TYPE | V1 ch5 | type | `StatusItem.statusTypeId` | Status items of type SHIPMENT_STATUS |
| SHIPPING AND HANDLING CHARGES | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId` | Value SHIPPING_CHARGES |
| SHIPPING DOCUMENT | V1 ch5 | entity | `ShippingDocument` | Direct match; links Document to shipment |
| SIZE | V1 ch2 | type | `ProductFeature.productFeatureTypeId` | Value SIZE; vol1 ch2 tag may be label split |
| SIZE CLASSIFICATION | V1 ch2 | type | `PartyClassificationGroup.partyClassificationTypeId` | Value SIZE_CLASSIFICATION |
| SKILL TYPE | V1 ch6 | entity | `SkillType` | Entity exists; no values seeded |
| SKU | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId` | Value SKU |
| SOFTWARE | V3 ch5 | none | (`Product.productTypeId`) | record exists, no value seeded; DIGITAL_GOOD differs |
| SOFTWARE FEATURE | V1 ch3 | type | `ProductFeature.productFeatureTypeId` | Value SOFTWARE_FEATURE |
| SPECIFIC CONTEXTUAL ROLE | V3 ch3 | entity | `WorkEffortPartyAssignment` | Per-context role entities: WorkEffortPartyAssignment, OrderRole, AgreementRole |
| SPONSOR | V3 ch3 | type | `WorkEffortPartyAssignment.roleTypeId` | Value SPONSOR |
| STANDARD FEATURE | V1 ch3 | type | `ProductFeatureAppl.productFeatureApplTypeId` | Value STANDARD_FEATURE |
| STANDARD TIME PERIOD | V1 ch8 | entity | `CustomTimePeriod` | Period with PeriodType, from and thru dates |
| STATE | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeId` | Value STATE |
| STATE-REGION | V3 ch7,9 | type | `Geo.geoTypeId` | Value STATE; REGION and PROVINCE also seeded |
| STATUS APPLICATION | V3 ch6 | entity | `OrderStatus` | Per-entity status history: OrderStatus, ShipmentStatus, WorkEffortStatus |
| STATUS TYPE | V1 ch2; V3 ch6,9 | entity | `StatusItem` | UDM STATUS TYPE is a status value |
| STATUS TYPE ASSOCIATION | V3 ch6,9 | entity | `StatusValidChange` | Valid from-to status pairs |
| STATUS TYPE ASSOCIATION RULE | V3 ch6,9 | none |  | StatusValidChange has transitions only; no rule kind |
| STATUS TYPE ASSOCIATION TYPE | V3 ch6,9 | none |  | Only one association kind: valid change |
| STATUS TYPE CATEGORY | V3 ch6,9 | entity | `StatusType` | StatusType groups status items |
| STATUS TYPE CATEGORY CLASSIFICATION | V3 ch6,9 | field | `StatusItem.statusTypeId` | Single category per status, not many-to-many |
| STATUS TYPE CATEGORY TYPE | V3 ch6,9 | field | `StatusType.parentTypeId` | Parent status type groups categories; no category type |
| SUB AGREEMENT | V1 ch4 | type | `AgreementItem.agreementItemTypeId` | Value SUBAGREEMENT |
| SUBASSEMBLY | V1 ch3 | type | `Product.productTypeId` | Value SUBASSEMBLY |
| SUBDIVISION | V3 ch7,9 | none | (`Geo.geoTypeId`) | record exists, no value seeded |
| SUBSIDIARY | V1 ch2 | type | `PartyRole.roleTypeId` | Value SUBSIDIARY |
| SUPPLIER | V1 ch2; V3 ch2,9 | type | `PartyRole.roleTypeId` | Value SUPPLIER |
| SUPPLIER PRODUCT | V1 ch3 | entity | `SupplierProduct` | Direct match |
| SUPPLIER RELATIONSHIP | V1 ch2 | type | `PartyRelationship.partyRelationshipTypeId` | Value SUPPLIER_REL |
| SUPPORT CALL | V1 ch2 | type | `CommunicationEventPurpose.communicationEventPrpTypId` | Value SUPPORT_CALL |
| SURCHARGE ADJUSTMENT | V1 ch4 | type | `OrderAdjustment.orderAdjustmentTypeId` | Value SURCHARGE_ADJUSTMENT |
| SURCHARGE COMPONENT | V1 ch3 | none | (`ProductPrice.productPriceTypeId`) | record exists, no value seeded |
| TASK | V1 ch2; V3 ch4 | type | `WorkEffort.workEffortTypeId` | Value TASK |
| TAX AND TARIFF DOCUMENT | V1 ch5 | type | `Document.documentTypeId` | Value TAX_TARIFF_DOCUMENT, child of SHIPPING_DOCUMENT |
| TAX DUE | V1 ch8 | type | `AcctgTrans.acctgTransTypeId` | Value TAX_DUE |
| TEAM | V1 ch2; V3 ch1 | none | (`Party.partyTypeId`) | record exists, no value seeded; INFORMAL_GROUP is broader |
| TELECOMMUNICATIONS NUMBER | V1 ch2; V3 ch1,7,9 | entity | `TelecomNumber` | Direct match |
| TELECOMMUNICATIONS NUMBER CLASSIFICATION | V3 ch7,9 | field | `PartyContactMechPurpose.contactMechPurposeTypeId` | Phone or fax known only via party purpose |
| TERM TYPE | V1 ch4 | entity | `TermType` | Direct match; values seeded |
| TERMINATION REASON | V1 ch9 | entity | `TerminationReason` | Entity exists; no values seeded |
| TERMINATION TYPE | V1 ch9 | entity | `TerminationType` | Direct match; FIRE, RESIGN, RETIRE seeded |
| TERRITORY | V1 ch2; V3 ch7,9 | type | `Geo.geoTypeId` | Value TERRITORY |
| THRESHOLD | V1 ch4 | type | `AgreementTerm.termTypeId` | Value THRESHOLD |
| TIME | V3 ch9 | none |  | No date or time dimension entity in trunk |
| TIME ENTRY | V1 ch6 | entity | `TimeEntry` | Direct match |
| TIME ENTRY BILLING | V1 ch7 | field | `TimeEntry.invoiceItemSeqId` | One invoice item per entry; no associative entity |
| TIME FREQUENCY MEASURE | V1 ch3 | type | `Uom.uomTypeId` | Value TIME_FREQ_MEASURE |
| TIMESHEET | V1 ch6 | entity | `Timesheet` | Direct match |
| TIMESHEET ROLE | V1 ch6 | entity | `TimesheetRole` | Direct match |
| TIMESHEET ROLE TYPE | V1 ch6 | entity | `RoleType` | Generic RoleType; no timesheet role family seeded |
| TRAINING CLASS TYPE | V1 ch9 | entity | `TrainingClassType` | Direct match; values seeded |
| TRANSACTION DETAIL | V1 ch8 | entity | `AcctgTransEntry` | Direct match |
| TRANSFER | V1 ch5 | type | `Shipment.shipmentTypeId` | Value TRANSFER |
| UNEMPLOYMENT CLAIM | V1 ch9 | entity | `UnemploymentClaim` | Direct match |
| UNEMPLOYMENT CLAIM STATUS TYPE | V1 ch9 | type | `StatusItem.statusTypeId` | Status items of type UNEMPL_CLAIM_STATUS |
| UNION | V1 ch9 | type | `PartyRole.roleTypeId` | Value UNION |
| UNIT OF MEASURE | V1 ch3 | entity | `Uom` | Direct match |
| UNIT OF MEASURE CONVERSION | V1 ch3 | entity | `UomConversion` | Direct match |
| UPCA | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId` | Value UPCA |
| UPCE | V1 ch3 | type | `GoodIdentification.goodIdentificationTypeId` | Value UPCE |
| UTILIZATION CHARGE | V1 ch3 | type | `ProductPrice.productPricePurposeId` | Value USAGE_CHARGE |
| VALID CONTACT MECHANISM ROLE | V1 ch2 | entity | `ValidContactMechRole` | Direct match |
| VALID RESPONSIBILITY | V1 ch9 | entity | `ValidResponsibility` | Direct match |
| VEHICLE | V1 ch5 | type | `FixedAsset.fixedAssetTypeId` | Value VEHICLE |
| WAREHOUSE | V1 ch2 | type | `Facility.facilityTypeId` | Value WAREHOUSE |
| WEB SITE COMMUNICATION | V1 ch2 | type | `CommunicationEvent.communicationEventTypeId` | Value WEB_SITE_COMMUNICATI |
| WITHDRAWAL | V1 ch7 | type | `FinAccountTrans.finAccountTransTypeId` | Value WITHDRAWAL |
| WORK EFF ASSET ASSIGN STATUS TYPE | V1 ch6 | type | `StatusItem.statusTypeId` | Status items of type FA_ASGN_STATUS |
| WORK EFFORT | V1 ch2; V3 ch4,6 | entity | `WorkEffort` | Direct match |
| WORK EFFORT ASSIGNMENT RATE | V1 ch6 | entity | `RateAmount` | Rate by work effort, party, rate type |
| WORK EFFORT ASSOCIATION | V1 ch6; V3 ch4 | entity | `WorkEffortAssoc` | Direct match |
| WORK EFFORT ASSOCIATION RULE | V3 ch4 | none |  | No rule kind on WorkEffortAssoc |
| WORK EFFORT ASSOCIATION TYPE | V3 ch4 | entity | `WorkEffortAssocType` | Direct match; values seeded |
| WORK EFFORT BILLING | V1 ch7 | entity | `WorkEffortBilling` | Direct match |
| WORK EFFORT BREAKDOWN | V1 ch6; V3 ch4 | type | `WorkEffortAssoc.workEffortAssocTypeId` | Value WORK_EFF_BREAKDOWN |
| WORK EFFORT CONCURRENCY | V1 ch6 | type | `WorkEffortAssoc.workEffortAssocTypeId` | Value WORK_EFF_CONCURRENCY |
| WORK EFFORT DELIVERABLE PRODUCED | V1 ch6 | entity | `WorkEffortDeliverableProd` | Direct match |
| WORK EFFORT DEPENDENCY | V1 ch6 | type | `WorkEffortAssoc.workEffortAssocTypeId` | Value WORK_EFF_DEPENDENCY |
| WORK EFFORT FIXED ASSET ASSIGNMENT | V1 ch6 | entity | `WorkEffortFixedAssetAssign` | Direct match |
| WORK EFFORT FIXED ASSET STANDARD | V1 ch6 | entity | `WorkEffortFixedAssetStd` | Direct match |
| WORK EFFORT GOOD STANDARD | V1 ch6 | entity | `WorkEffortGoodStandard` | Direct match |
| WORK EFFORT INVENTORY ASSIGNMENT | V1 ch6 | entity | `WorkEffortInventoryAssign` | Direct match |
| WORK EFFORT INVENTORY PRODUCED | V1 ch6 | entity | `WorkEffortInventoryProduced` | Direct match |
| WORK EFFORT PARTY ASSIGNMENT | V1 ch6 | entity | `WorkEffortPartyAssignment` | Direct match |
| WORK EFFORT PRECEDENCY | V1 ch6 | type | `WorkEffortAssoc.workEffortAssocTypeId` | Value WORK_EFF_PRECEDENCY |
| WORK EFFORT PRECEDENT | V3 ch4 | type | `WorkEffortAssoc.workEffortAssocTypeId` | Value WORK_EFF_PRECEDENCY |
| WORK EFFORT PRECEDENT TYPE | V3 ch4 | entity | `WorkEffortAssocType` | Children of WORK_EFF_DEPENDENCY seeded |
| WORK EFFORT PURPOSE TYPE | V1 ch6 | entity | `WorkEffortPurposeType` | Direct match; values seeded |
| WORK EFFORT ROLE TYPE | V1 ch6 | entity | `RoleType` | Generic RoleType used by WorkEffortPartyAssignment |
| WORK EFFORT SKILL STANDARD | V1 ch6 | entity | `WorkEffortSkillStandard` | Direct match |
| WORK EFFORT STATUS | V1 ch2 | entity | `WorkEffortStatus` | Status history row per change |
| WORK EFFORT STATUS TYPE | V1 ch6 | type | `StatusItem.statusTypeId` | WORK_EFFORT_STATUS family, e.g. CALENDAR_STATUS, TASK_STATUS |
| WORK EFFORT TYPE | V1 ch6; V3 ch4,8 | entity | `WorkEffortType` | Direct match; values seeded |
| WORK EFFORT TYPE ASSOCIATION | V1 ch6 | none |  | No type-level association; trunk uses template work efforts |
| WORK EFFORT TYPE BREAKDOWN | V1 ch6 | none |  | No type-level breakdown; trunk uses template work efforts |
| WORK EFFORT TYPE DEPENDENCY | V1 ch6 | none |  | No type-level dependency; trunk uses template work efforts |
| WORK FLOW | V1 ch6 | type | `WorkEffort.workEffortTypeId` | UDM purpose; trunk seeds WORK_FLOW as type |
| WORK ORDER ITEM | V1 ch6 | type | `OrderItem.orderItemTypeId` | Value WORK_ORDER_ITEM |
| WORK ORDER ITEM FULFILLMENT | V1 ch6 | entity | `WorkOrderItemFulfillment` | Direct match |
| WORK REQUIREMENT | V1 ch4 | type | `Requirement.requirementTypeId` | Value WORK_REQUIREMENT |
| WORK REQUIREMENT FULFILLMENT | V1 ch6 | entity | `WorkRequirementFulfillment` | Direct match |
| WORKER | V1 ch6; V3 ch3,9 | type | `WorkEffortPartyAssignment.roleTypeId` | Value WORKER |
