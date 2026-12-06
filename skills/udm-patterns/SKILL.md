---
name: udm-patterns
description: |
  Find the Universal Data Model (UDM) pattern and the Apache OFBiz trunk record for a business fact. Use when
  - Writing data statements and mapping them to trunk's data model.
  - Reviewing a design that names, adds or changes an entity or field.
  - Judging an overlap on stored facts during gap and overlap analysis.
---

# Universal Data Model patterns in OFBiz trunk

OFBiz's data model comes from the Universal Data Model in Len Silverston's
*The Data Model Resource Book*, volumes 1 and 3. `patterns.md` beside this
file lists every entity of those books, with the trunk record that carries it.

## Steps

1. Write one data statement for each fact the business records.
2. Find the fact's book entity in `patterns.md`.
3. Start from the trunk record it lists. Open its entity definition in trunk
   and confirm the field and its meaning before you cite it.
4. A row marked `none` is a fact trunk does not carry. It goes under "Flags for
   the Expert User", with the book entity named. It never becomes a new entity,
   field or extend-entity inside the design.

## Example

"A customer belongs to a customer group for campaigns." The book entity is
CUSTOMER CATEGORY CLASSIFICATION, a party in a classification group. Look it
up in `patterns.md` for the trunk record and confirm it in the
party entity model.
