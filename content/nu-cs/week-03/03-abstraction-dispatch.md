---
id: w03-03-abstraction-dispatch
title: "Abstraction, abstract classes and double dispatch"
week: 3
order: 3
minutes: 45
objectives:
  - explain abstraction as hiding details behind an essential interface
  - write an abstract class with a template method
  - explain why Java picks overloads at compile time (single dispatch)
  - implement double dispatch (the Visitor idea), and compare it with a sealed pattern switch
sources:
  - {id: nu-ccobjprg, scope: "Week 5/Module 5 Abstraction.pdf: abstraction, 5.1 double dispatch"}
  - {id: nu-ccobjprg, scope: "Week 7/Abstraction Source Code (OOP).pdf"}
verified: false
---
# Abstraction, abstract classes and double dispatch

**Abstraction** means showing what something does and hiding how. You drive a car through a wheel and two
pedals, not by timing the fuel injectors. In code, an abstraction is a small set of operations that callers
use while the details stay free to change.

## Abstract classes and the template method

An `abstract` class cannot be instantiated. It can mix finished methods with `abstract` ones that
subclasses must fill in. A common use is the **template method**: the parent fixes the steps of an
algorithm, and subclasses supply the varying steps.

```java
abstract class Report {
    // the template: the order of steps is fixed and final
    final String render() {
        return header() + "\n" + body() + "\n-- end --";
    }
    String header() { return "REPORT"; }   // default step, may be overridden
    abstract String body();                // varying step, must be provided
}

class GradeReport extends Report {
    private final double avg;
    GradeReport(double avg) { this.avg = avg; }
    String body() { return String.format("Average: %.2f", avg); }
}
```

`final` on `render` stops subclasses from changing the order of steps. They can only change the steps themselves.

## Single dispatch: what Java decides at run time, and what it doesn't

Java picks an **overridden** method at **run time**, from the receiver object's class (week 1). But it
picks an **overloaded** method at **compile time**, from the declared types of the arguments:

```java
class Printer {
    void print(Shape s)  { System.out.println("some shape"); }
    void print(Circle c) { System.out.println("a circle"); }
}

Shape s = new Circle(1);
new Printer().print(s);      // "some shape": the compiler saw the type Shape
```

Only **one** object's run-time type, the receiver's, influences the choice. That is called **single dispatch**.

## Double dispatch: choosing by two run-time types

Some operations depend on **two** objects' actual types: collisions between game objects, area or export
by shape and by format, operations on syntax-tree nodes. **Double dispatch** chains two virtual calls, so
each one resolves one type:

```java
interface Shape { <R> R accept(ShapeVisitor<R> v); }          // call 1: dispatch on the shape

record Circle(double r) implements Shape {
    public <R> R accept(ShapeVisitor<R> v) { return v.visit(this); }   // 'this' is statically a Circle
}
record Rect(double w, double h) implements Shape {
    public <R> R accept(ShapeVisitor<R> v) { return v.visit(this); }
}

interface ShapeVisitor<R> {                                    // call 2: dispatch on the visitor
    R visit(Circle c);
    R visit(Rect r);
}

class Area implements ShapeVisitor<Double> {
    public Double visit(Circle c) { return Math.PI * c.r() * c.r(); }
    public Double visit(Rect r)   { return r.w() * r.h(); }
}

Shape s = new Circle(1);
double a = s.accept(new Area());   // Circle.accept → Area.visit(Circle): both types resolved
```

Inside `Circle.accept`, the expression `this` has the static type `Circle`, so the compiler picks
`visit(Circle)`. The first call chose the shape, and the second call chooses the operation. This is the
**Visitor** pattern. New operations (`Perimeter`, `SvgExport`) are new visitor classes, and the shapes never change.

## The modern alternative: sealed types + pattern switch

With a sealed hierarchy (last lesson), Java 21 can do the same in one place:

```java
static double area(Shape s) {
    return switch (s) {
        case Circle c -> Math.PI * c.r() * c.r();
        case Rect r   -> r.w() * r.h();
    };
}
```

| | Visitor (double dispatch) | Sealed + pattern switch |
|---|---|---|
| Adding an operation | new visitor class | new method with a switch |
| Adding a type | change every visitor | change every switch (the compiler finds them) |
| Works in any Java version | yes | Java 21+ |
| Boilerplate | `accept` in every class | none |

Both make the "missing case" a compile error. New Java code usually uses the switch. You still need to know
the Visitor, because many libraries and compilers use it.

## Summary

- Abstraction exposes the essential operations and hides details. Abstract classes mix finished and abstract methods.
- Template method: a final skeleton in the parent, with varying steps in subclasses.
- Java dispatches overrides on the receiver at run time, but overloads on declared types at compile time (single dispatch).
- Double dispatch (Visitor) resolves two run-time types with two calls. Sealed types + pattern switch are the modern alternative.
