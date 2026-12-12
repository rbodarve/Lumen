---
id: w03-02-subtyping-lsp
title: "Subtyping and the Liskov substitution principle"
week: 3
order: 2
minutes: 40
objectives:
  - define subtyping as substitutability, not just "extends compiles"
  - state the Liskov rules for preconditions, postconditions and invariants
  - spot an LSP violation (the square/rectangle case) and redesign it
  - use instanceof pattern matching and sealed types where a closed set of subtypes fits better
sources:
  - {id: nu-ccobjprg, scope: "Week 4/Module 4 Polymorphism.pdf: 4.1 subtyping, preconditions and postconditions"}
verified: false
---
# Subtyping and the Liskov substitution principle

Polymorphism lets a `Person` variable hold an `Employee`. The compiler accepts any subclass. But
"it compiles" is not enough. The subclass must **behave** so that every piece of code written for the
parent still works. That is what **subtyping** really means.

## Substitutability

$S$ is a **subtype** of $T$ when an object of type $S$ can be used wherever a $T$ is expected, without the
program noticing anything wrong. Barbara Liskov stated this as the **Liskov substitution principle (LSP)**.
Java checks the **syntax**: method names, parameter and return types. The **behaviour** is your job.

## Contracts: pre-, postconditions and invariants

Every method has a contract, even if it is only in comments:

- **Precondition**: what must be true **before** the call (e.g. `amount > 0`).
- **Postcondition**: what the method guarantees **after** the call (e.g. balance grew by `amount`).
- **Invariant**: what is always true for the object (e.g. `balance >= 0`).

LSP in contract terms. An override may:

| | Allowed | Not allowed |
|---|---|---|
| Preconditions | keep or **weaken** them (accept more) | **strengthen** them (reject inputs the parent accepted) |
| Postconditions | keep or **strengthen** them (promise more) | **weaken** them (deliver less) |
| Invariants | keep them | break them |
| Exceptions | throw the same or narrower types | throw new checked exceptions callers do not expect |

The intuition: a caller wrote code against the parent's promise. A subtype may be more generous, but never stingier.

## The classic violation: Square extends Rectangle

Mathematically, every square is a rectangle. In code:

```java
class Rectangle {
    protected int w, h;
    void setWidth(int w)  { this.w = w; }
    void setHeight(int h) { this.h = h; }
    int area() { return w * h; }
}

class Square extends Rectangle {
    @Override void setWidth(int w)  { this.w = w; this.h = w; }   // keep it square
    @Override void setHeight(int h) { this.w = h; this.h = h; }
}

static void stretch(Rectangle r) {
    r.setWidth(5);
    r.setHeight(4);
    assert r.area() == 20;      // true for Rectangle, 16 for Square
}
```

`Rectangle.setWidth` had an unwritten postcondition: "the height does not change". `Square` weakened it,
so `stretch` breaks. The fix is not cleverer overriding. The "is-a" fails **for mutable shapes**. Options:

- Make shapes **immutable** (`record Rectangle(int w, int h)`, `record Square(int side)`). Without setters,
  nothing breaks. Both can implement `Shape { int area(); }`.
- Do not relate them by inheritance at all. Use a common interface.

## Checking types: instanceof with patterns

Sometimes you must branch on the actual type. Java 16+ pattern matching binds a variable in one step:

```java
if (shape instanceof Circle c) {          // test and cast together
    System.out.println(c.radius());
}
```

If you write long `instanceof` chains, ask first whether the behaviour belongs **in** the classes as an
overridden method. That is the polymorphic alternative.

## Sealed types: a closed set of subtypes

When the set of subtypes is fixed and known, Java 17+ **sealed** types let the compiler check that every
case is handled:

```java
sealed interface Shape permits Circle, Rect {}
record Circle(double r) implements Shape {}
record Rect(double w, double h) implements Shape {}

static double area(Shape s) {
    return switch (s) {                    // Java 21: pattern matching for switch
        case Circle c -> Math.PI * c.r() * c.r();
        case Rect r   -> r.w() * r.h();
    };                                     // no default needed: the compiler knows all cases
}
```

Adding a new `Shape` without updating the `switch` becomes a **compile error**, not a silent bug.

## Summary

- A subtype must be usable wherever its parent is expected: the Liskov substitution principle.
- Overrides may weaken preconditions and strengthen postconditions, never the reverse, and must keep invariants.
- Mutable Square extends Rectangle breaks LSP. Immutable types or a shared interface fix it.
- Use `instanceof` patterns sparingly. Sealed types + pattern `switch` give compiler-checked closed hierarchies.
