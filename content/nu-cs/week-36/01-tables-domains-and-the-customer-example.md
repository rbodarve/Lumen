---
id: w36-01-tables-domains-and-the-customer-example
title: "Tables and domains: auditing the Customer example"
week: 36
order: 1
minutes: 35
objectives:
  - state the four requirements a table must meet to be a relation
  - define a domain and write it as a CHECK constraint in SQLite
  - explain why codes such as zip and phone numbers are stored as text, not numbers
  - find domain violations in sample data before they reach a database
sources:
  - {id: nu-ctinfmgl, scope: "03 - The Relational Database Model/The Relational Model.pdf (relations, the four requirements, domains, the Customer example table, schema notation)"}
verified: false
---
# Tables and domains: auditing the Customer example

The Relational Model deck builds everything on one small Customer table. It has an ID, a first and last name, a street, a city, a zip and a phone. The deck uses the table to explain relations and domains. The table itself breaks several of the rules the deck states. Finding those breaks is good practice, because real data breaks the same rules.

## What makes a table a relation

The deck gives four requirements. A table that meets all four is a relation in Codd's sense.

1. Every column has a unique name.
2. All values in one column come from the same domain.
3. Each cell holds a single value.
4. No two rows are identical.

Two more facts follow from the definition, although the deck does not list them. The order of the rows carries no meaning. The order of the columns carries no meaning either. A query that depends on "the third row" is depending on something the model does not promise.

Requirement 3 is the one that real projects break most often. A `phones` column that holds `"0917..., 0928..."` looks harmless. It turns every search for one number into string parsing, and nothing stops a typo in the separator.

## Domains

A **domain** is the set of values a column is allowed to hold. "Text" is a data type, not a domain. "Four digits" is a domain. "One of single, married, widowed, separated, divorced, annulled" is a domain.

A data type is the coarse filter. A domain is the business rule. SQLite lets you write the rule next to the column as a CHECK constraint:

```sql
CREATE TABLE customer (
  id      INTEGER PRIMARY KEY,
  email   TEXT NOT NULL UNIQUE
          CHECK (length(email) - length(replace(email, '@', '')) = 1),
  zip     TEXT CHECK (zip GLOB '[0-9][0-9][0-9][0-9]'),
  status  TEXT CHECK (status IN ('single', 'married', 'widowed',
                                 'separated', 'divorced', 'annulled'))
);
```

The email check counts the `@` signs by deleting them and comparing lengths. It is not a full email validator; no short rule is. It does catch the most common typing errors.

## What the example table gets wrong

**The zip domain.** The deck says the Zip column is limited to five numeric characters. Every zip in its own table has four digits. Philippine postal codes have four digits, so the stated domain and the data disagree. A CHECK constraint with five digits would reject every row the deck shows.

**Zip as a number.** The deck also says the zip can only be numeric. The characters are digits, but the value is a code, not a quantity. Nobody adds two zip codes or takes their average. Stored as an INTEGER, a code with a leading zero loses it: SQLite turns `'02139'` into `2139`. Store codes as TEXT and constrain the characters. The same rule holds for phone numbers, student numbers and ISBNs.

**The phone column.** All three customers have the same phone number. That may be a placeholder. In a real table it would be a warning sign: either the data are fake, or three customers share one number and the column cannot identify anyone.

**The emails.** The deck's slides on keys show the Customer table again, with an Email column. All three sample emails contain two `@` signs. One has a second `@` inside the domain (`mail@national-u...`); the other two have `@@`. None can receive mail. The one-`@` CHECK above rejects all three.

**Marital status.** The deck's domain for marital status lists married, single and divorced. That leaves out widowed and separated people, and annulment, which is the common legal route in the Philippines. A domain that is too small forces wrong data in: the clerk picks the nearest wrong option. When the list may grow, a small lookup table with a foreign key is easier to extend than a CHECK list.

## Schema notation

The deck writes a relation as `Customer(CustomerID, FirstName, LastName, ...)`, with the primary key underlined. Plain text cannot underline, so this course marks the key with a trailing `PK` instead, as in `Customer(CustomerID PK, FirstName, ...)`. Both notations say the same thing.

## Checking sample data before it goes in

A CHECK constraint stops a bad row at insert time. During design, it helps to run the same rules over sample data first. That shows whether the rules match reality, as the zip case shows. A rule that rejects every real row is a wrong rule, not bad data.

## Summary

- A relation has unique column names, one domain per column, one value per cell and no duplicate rows.
- A domain is a business rule about values. A data type is only its rough outline.
- Codes made of digits are text.
- The deck's own example violates its zip domain, has three malformed emails and has an incomplete status list.
