---
name: manage-manufacturing
description: Write OFBiz code that drives trunk manufacturing - bills of materials, routings, production runs, component issue and reservation, declaring goods, run costs, MRP and requirements, quick runs and disassembly. Use when - Writing a service that creates, starts, issues, declares, completes or costs a production run. - Calling MRP or turning requirements into production runs. - Setting up a bill of materials or a routing in code. - Moving stock into or out of manufacturing.
---

<!--
Licensed to the Apache Software Foundation (ASF) under one
or more contributor license agreements.  See the NOTICE file
distributed with this work for additional information
regarding copyright ownership.  The ASF licenses this file
to you under the Apache License, Version 2.0 (the
"License"); you may not use this file except in compliance
with the License.  You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an
"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
KIND, either express or implied.  See the License for the
specific language governing permissions and limitations
under the License.
-->
<!-- WRONG: OrderHeaderAndItems is a View Entity -->
<eca entity="OrderHeaderAndItems" operation="store" event="return">
    <action service="triggerCustomLogic" mode="sync"/>
</eca>
```
**Why this is wrong**: View Entities are virtual joins. The OFBiz Entity Engine does not fire database events (`create`, `store`, `remove`) on views—it fires them on the underlying physical tables. An EECA on a View Entity will either never trigger, or will trigger inconsistently and cause deep system confusion.

### 4. Find Operation (EECA ANTI-PATTERN)
**NEVER** attach an EECA to a `find` operation unless absolutely unavoidable and closely monitored.
```xml
<!-- WRONG: High performance risk -->
<eca entity="Product" operation="find" event="return">
    <action service="triggerExpensiveCheck" mode="sync"/>
</eca>
```
**Why this is dangerous**: Find operations are executed continuously by the system (UI lookups, internal service logic, batch processing). Intercepting every `find` operation on a core entity like `Product` adds massive latency to the system and will destroy database throughput.

### 5. Product Keyword Indexing EECA
Automatically indexing keywords whenever a Product is created or updated.
```xml
<eca entity="Product" operation="create" event="return">
    <action service="indexProductKeywords" mode="sync" value-attr="productInstance"/>
</eca>
<eca entity="Product" operation="store" event="return">
    <action service="indexProductKeywords" mode="sync" value-attr="productInstance"/>
</eca>
```

# Skill: Drive trunk manufacturing from plugin code

## Goal
Call trunk's own manufacturing services, in trunk's order, so trunk writes its own records. A plugin service adds checks and inputs around them. It never rewrites what a trunk service already does.

## Before you write a step
1. Find the trunk service for the business verb. Search `applications/manufacturing/servicedef` for it: create, issue, reserve, declare, produce, complete, close, decompose, cost, approve. If one exists, call it.
2. Read the ECAs on every service you call: `applications/manufacturing/servicedef/secas.xml` and the product and order `secas.xml`. An ECA may already run the next step. Never call the service an ECA already runs.
3. Read the reference for the flow below. It lists the call order, the rows each call writes, the status each call needs, and the traps.

## Flows

| Flow | Reference |
| :--- | :--- |
| Bill of materials: create, replace, end-date, explode | references/D1-bom.md |
| Routing and routing tasks, product to routing link | references/D2-routing.md |
| Production run: create, status chain, calendars, cancel | references/D3-run-lifecycle.md |
| Issue and reserve components | references/D4-issue-reserve.md |
| Declare and produce goods, lots, return material | references/D5-produce-declare.md |
| Task and run costs, product standard cost | references/D6-costs.md |
| MRP, requirements, runs from requirements | references/D7-mrp.md |
| Quick run, quick start, disassembly, runs for orders | references/D8-quick-decompose.md |

## Traps seen in practice
- Approving an internal requirement already creates its production run. The ECA on `updateRequirement` calls `createProductionRunFromRequirement` (secas.xml:23-28). Calling it again makes a second run.
- Disassembly is `decomposeInventoryItem`, once per source inventory item. It writes the work effort, the issue record and the component costs. Writing inventory item details by hand skips all three.
- A component added to a run is `addProductionRunComponent`. It checks the run status and picks the first task. Calling `createWorkEffortGoodStandard` skips both.
- `cancelProductionRun` sets the cancelled statuses but does not free reserved stock. Release each reservation with `releaseProductionRunTaskComponent` first.
- A Groovy `run service:` call throws on an error return. Catch it, or use `dispatcher.runSync` and check the result, when the caller must return its own error.
- Issuing, producing and completing post to the ledger. A facility owner needs a party accounting preference and an open fiscal period, or the call fails.
