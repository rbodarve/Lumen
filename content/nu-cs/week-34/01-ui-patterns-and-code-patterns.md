---
id: w34-01-ui-patterns-and-code-patterns
title: "UI patterns and code patterns: what 'design patterns applied' should show"
week: 34
order: 1
minutes: 40
objectives:
  - tell user-interface design patterns from software design patterns
  - explain why course outcome 1 asks for the second kind
  - apply the Strategy pattern so that a new payment method needs no change to existing code
  - apply the Observer pattern so that every view of a cart updates when the cart changes
sources:
  - {id: nu-ccsfen2l, scope: "Week 11/Design Patterns Applied.pdf (five patterns: grid system, sticky header, big menu, product filtering, search bar); Week 14/Loop-Project-Documentation-Soft-Eng-2.pdf (Design Patterns Applied section, scope and limitations, recommendations for future work); Week 8/Reliable Programming.pdf (design patterns, Observer); syllabus (CO1, week 3)"}
verified: false
---
# UI patterns and code patterns: what 'design patterns applied' should show

The Week 11 folder holds one page that the team later pasted into its final documentation: "Design Patterns Applied". It lists five patterns: a grid layout, a sticky header, a big drop-down menu, product filtering and a search bar. Each is a sensible choice for a shop. None of them is what course outcome 1 asks for.

## Two meanings of "design pattern"

The phrase has two common meanings.

- **User-interface patterns** are recurring solutions to layout and navigation problems: grids, sticky headers, mega menus, breadcrumbs, faceted filters. They describe what the user sees.
- **Software design patterns** are recurring solutions to problems in the structure of code. The week 33 deck on reliable programming defines them this way: object-oriented, described in terms of classes and objects, and grouped as creational, structural and behavioural. Observer is its example.

Course outcome 1 reads: "improve an existing software by adopting an appropriate design pattern, translate the program design and specifications into actual program codes." Syllabus week 3 cites Pressman's chapter on design patterns and lists "implementation exercises". That is the second meaning. A grader looking for CO1 evidence will look for classes, not menus.

The team's list is still useful. It belongs under the user-interface mockups, where it explains why the screens look the way they do. The "Design Patterns Applied" section needs at least one code pattern, the problem it solved, and the code before and after.

## Strategy: payment methods

The project's scope allows only cash on delivery. Its list of future work puts GCash, PayMaya and other payment APIs first. That is exactly the situation the **Strategy** pattern is for: one job (compute the fee, take the payment) done in several interchangeable ways.

Without the pattern, the checkout code grows a branch for each method:

```python
def total(subtotal, method):
    if method == "cod":
        return subtotal + (50 if subtotal < 1000 else 0)
    elif method == "card":
        return subtotal * 1.02
    # every new method edits this function
```

With it, each method is an object with the same interface, and checkout never changes:

```python
class CashOnDelivery:
    def fee(self, subtotal):
        return 50 if subtotal < 1000 else 0

class Card:
    def fee(self, subtotal):
        return round(subtotal * 0.02, 2)

def total(subtotal, method):
    return subtotal + method.fee(subtotal)
```

Adding GCash means adding one class. The checkout function, and its tests, stay as they are. The fees here are made up for the example; the point is where the change lands.

## Observer: one cart, several views

The documentation describes a cart page whose total updates when items are selected, removed or changed in quantity. Several parts of the screen show the cart's state: the total, the header's cart badge, the checkout button. If each computes that state on its own, they can disagree. (The bug table shows two cart bugs of a different kind. Bug 010, "checked items in the cart displays wrong sum", was fixed in the backend computation, and bug 009, cart items not removed after checkout, by clearing the cart in the database. Both were server-side errors, which Observer does not prevent.)

**Observer** removes the risk of disagreeing views at the root. The cart (the subject) keeps a list of observers. Whenever it changes, it calls each one with the new state. The total, the header's cart badge and the checkout button all subscribe. None of them computes the cart's state on its own, so none can disagree with it.

```python
class Cart:
    def __init__(self):
        self.items, self._observers = {}, []

    def subscribe(self, fn):
        self._observers.append(fn)

    def set_qty(self, name, price, qty):
        if qty <= 0:
            self.items.pop(name, None)
        else:
            self.items[name] = (price, qty)
        total = sum(p * q for p, q in self.items.values())
        for fn in self._observers:
            fn(total)
```

The deck lists Observer's costs too: the subject does not know how its data is displayed, and it does not learn when an observer fails to update. In a React front end, state hooks and context play the observer role. The documentation mentions the React Context API, so writing up how that context is used would show this pattern well.

## What the section should contain

For each pattern: the name; the problem in this project (with the bug or feature that showed it); the classes or modules involved; a short before-and-after excerpt; and the trade-off accepted. One pattern done this way is better evidence for CO1 than five named without code.
