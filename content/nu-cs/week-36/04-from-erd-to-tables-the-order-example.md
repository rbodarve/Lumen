---
id: w36-04-from-erd-to-tables-the-order-example
title: "From ERD to tables: the order example"
week: 36
order: 4
minutes: 35
objectives:
  - turn one-to-many and many-to-many relationships into tables with foreign keys
  - show why one ProductID column in Order contradicts a one-or-many cardinality
  - design an order-line junction table with its own attributes and composite key
  - tell redundant copies apart from historical snapshots in an order table
sources:
  - {id: nu-ctinfmgl, scope: "04 - Entity Relationship Modeling/Entity Relationship Diagram.pdf (cardinalities for customer, order and product; primary key; foreign key rules; the Order table with CustomerName and ProductID)"}
verified: false
---
# From ERD to tables: the order example

The ERD deck builds a diagram with three entities: Customer, Order and Product. It finds the cardinalities carefully with the two questions from lesson 03. Then it turns the diagram into tables and loses one of those cardinalities on the way. This lesson follows the deck's steps and repairs the last one.

## The mapping rules

An ER diagram becomes tables by three rules:

1. Each entity type becomes a table. Its key becomes the primary key.
2. A **one-to-many** relationship becomes a foreign key on the **many** side. Each order stores the one customer it belongs to.
3. A **many-to-many** relationship becomes a new table, a **junction table**. It holds a foreign key to each side.

Rule 2 puts the foreign key on the many side because each row there has exactly one partner. A customer has many orders, so a column in Customer could not hold them all. That would be a repeating group, which lesson 01 ruled out.

## What the deck found

The deck's cardinalities are right:

| Relationship | From the deck | Type |
|---|---|---|
| Customer to Order | a customer has 0 or many orders; an order has exactly 1 customer | one-to-many |
| Order to Product | an order has 1 or many products; a product is in 0 or many orders | many-to-many |

By rule 2, Order gets a CustomerID foreign key. The deck does this.

## Where the deck goes wrong

For Order and Product, the deck adds a ProductID column to Order "to know the product that is being sold". It then says Order now has two foreign keys.

One ProductID column holds one product. The deck's own cardinality says an order can have many. Try to store an order with two products:

- Put two rows with the same OrderID: the primary key rejects the second row.
- Give the second row a new OrderID: it is now a different order, with its own customer and shipping address.
- Add ProductID2, ProductID3 columns: a repeating group again, and someone always buys one item more than you planned for.

None of these work. By rule 3, a many-to-many relationship needs a junction table.

## The order-line table

```text
Customer(CustomerID PK, FirstName, LastName, Email)
Product(ProductID PK, Name, Price)
Order(OrderID PK, CustomerID FK, OrderDate, ToStreet, ToCity, ToZip, ShipDate)
OrderLine(OrderID FK, ProductID FK, Quantity, UnitPrice)
          PK (OrderID, ProductID)
```

OrderLine has one row per product per order. Its primary key is the pair of foreign keys: one order lists each product at most once. If the same product is bought twice, Quantity goes up; no second row is needed.

A junction table is often a real entity with its own attributes. Here, **Quantity** belongs to neither side. It is a fact about this product in this order. Most order lines also store **UnitPrice**. That is not a copy of Product.Price. It is the price at the time of the sale. When the shop changes Product.Price next month, last month's orders must still add up to what the customer paid.

## Snapshot or redundancy?

The deck's Order table also stores CustomerName, ToStreet, ToCity and ToZip. Are these redundant?

**CustomerName is redundant.** The order already stores CustomerID, and the name can be looked up. Storing it twice lets the two copies disagree after the customer fixes a typo in their name.

**The shipping address is a snapshot.** It records where this parcel went. A customer who moves next year must not change where last year's parcel was delivered. The week 35 lesson on redundancy made the same point about delivery addresses.

The test is one question: if the source value changes, should this copy change too? If yes, the copy is redundant; store a foreign key instead. If no, it is a historical fact and belongs in the table.

## Querying the result

With the junction table, an order's total is a join and a sum:

```sql
SELECT o.OrderID, SUM(l.Quantity * l.UnitPrice) AS total
FROM "Order" o
JOIN OrderLine l ON l.OrderID = o.OrderID
GROUP BY o.OrderID;
```

`Order` is a reserved word in SQL, so the table name needs double quotes. Many designs avoid this by naming the table `orders` or `purchase`.

## Summary

- One-to-many: a foreign key on the many side.
- Many-to-many: a junction table with a foreign key to each side.
- One ProductID column in Order cannot store an order with several products.
- Quantity and the price at sale time belong in the junction table.
- A copy that must follow its source is redundant; a copy that must not is a snapshot.
