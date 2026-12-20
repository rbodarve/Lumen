---
id: w34-03-checkout-orders-and-the-tests-that-missed
title: "Checkout, orders and the tests that missed them"
week: 34
order: 3
minutes: 40
objectives:
  - find the state a checkout can lose when it changes the cart before the order exists
  - explain why prices and quantities sent by the browser must be checked again on the server
  - model order statuses as a state machine with allowed transitions
  - write test cases for the partitions a happy-path test table leaves out
sources:
  - {id: nu-ccsfen2l, scope: "Week 14/Loop-Project-Documentation-Soft-Eng-2.pdf (front-end and back-end implementation details: view product, cart, checkout, payment, cancel and update order endpoints, order security; Table 7 test cases; Table 8 results; Table 9 bug tracking: BUG003, BUG006, BUG007, BUG009, BUG010, BUG015); Week 9/Software Testing.pdf (partitions, feature and system tests)"}
verified: false
---
# Checkout, orders and the tests that missed them

The implementation section of the team's documentation describes the cart, checkout and order endpoints in detail, and the bug table records what went wrong. Read together, they show where an online shop's logic is fragile and which tests would have found the problems. This lesson uses only what the document says; where it is silent, the lesson asks the question instead of guessing.

## Checkout changes the cart too early

The documented checkout works like this:

1. the cart page filters the selected items;
2. it removes them from the cart through `/api/cart/RemoveMultiple`;
3. it sends the user to the payment page, with the selected items as query parameters;
4. the payment page places the order.

Step 2 happens before the order exists. A user who opens the payment page and then closes the tab, loses the connection, or presses Back has lost those items from the cart, and no order was placed. The safe order is the reverse: create the order, then remove exactly the ordered items from the cart, both in one server-side operation.

Bug 009 adds a second question. Its fix is "backend logic to clear the cart collection after successful order creation". If that clears the whole cart, a user who checked out two of five items loses the other three. The front-end text says only selected items are included. The document does not say which behaviour won, so this needs a test: select two of five items, check out, and expect three to remain.

## Never trust the browser's numbers

The selected items travel to the payment page in the URL. Bug 015 already moved personal data out of query parameters, which was the right call. Prices and quantities need the same caution. Anyone can edit a URL, or call the API directly. Whatever the browser sends, the server must recompute the total from its own product prices. It must also check stock again at the moment of placing the order.

The product page disables the quantity button at the stock limit, and the cart's update endpoint checks stock. Both help, but the document does not say whether placing the order checks stock. Two shoppers can each have the last unit in their carts, and only a check at order time, done in a single database update, stops both orders from succeeding.

## Orders as a state machine

Orders move through To Approve, To Ship, To Receive, Completed and Cancelled. The cancel endpoint allows cancelling only in To Approve or To Ship. The update endpoint "ensures the new status is valid". A small table makes "valid" exact:

```text
To Approve -> To Ship, Cancelled
To Ship    -> To Receive, Cancelled
To Receive -> Completed
Completed  -> (none)
Cancelled  -> (none)
```

With the table in code, the update endpoint checks `new in ALLOWED[old]`, and the tests can try every pair: 5 × 5 = 25 cases, of which only 5 are allowed. Two smaller points: the cancel endpoint uses the HTTP DELETE method but keeps the order and only changes its status, so PATCH or POST says what it does. And "users can only manage their own orders" needs a matching rule for the admin, who updates every order. The document lists "stricter authentication tools" for the admin under future work, which suggests this is a known gap.

## What the tests covered

All 17 test cases passed. Two of them test invalid input (a malformed email and a wrong password). The rest follow the happy path. The bug table shows what the tests missed, because each bug is a partition that no test case covers:

| Partition | Bug or risk | Missing test |
|---|---|---|
| same product added twice | BUG003 | quantity becomes 2, one cart line |
| empty cart | BUG006 | checkout disabled, API rejects it |
| cancel when stock is zero | BUG007 | cancel succeeds, stock goes up |
| partial checkout | BUG009 | unselected items remain |
| totals of checked items | BUG010 | total equals sum of checked lines |
| abandoned payment | lost cart items | cart unchanged, no order |
| edited price in URL | tampering | server total ignores the URL |
| another user's order | access control | 403 or 404 for someone else's order ID |
| invalid status change | state machine | Completed → To Ship rejected |

Each fixed bug should leave a test behind, so the bug cannot return unnoticed. That turns the bug table into a regression suite.
