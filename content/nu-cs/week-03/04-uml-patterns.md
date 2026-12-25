---
id: w03-04-uml-patterns
title: "Modelling and patterns: UML class diagrams and common design patterns"
week: 3
order: 4
minutes: 50
objectives:
  - say what formal models add to OOP design, and where UML fits among them
  - "read and draw a UML class diagram: classes, visibility, association, aggregation, composition, inheritance, realisation"
  - name the three pattern families and give examples of each
  - implement Factory Method, Singleton, Strategy and Observer, and know when each fits
sources:
  - {id: nu-ccobjprg, scope: "Week 6/Module 6 Formal Models in OOP.pdf: Object-Z, UML, OO Petri nets, algebraic specification; UML diagram types"}
  - {id: nu-ccobjprg, scope: "Week 7/Module 7 Design Patterns.pdf: creational, structural and behavioural patterns, 7.1 creational patterns"}
  - {id: nu-ccobjprg, scope: "Week 13/CCOBJPGL Final Program.pdf; Week 14/employeeCompany.java (final project code)"}
verified: false
---
# Modelling and patterns: UML class diagrams and common design patterns

Small programs fit in your head. Larger ones need a way to **describe** a design before and while you build
it, and a shared vocabulary for designs that keep coming back. This lesson covers both: models and **patterns**.

## Formal models, briefly

A **formal model** describes a system's structure and behaviour precisely enough to analyse it. The course
module lists several:

| Model | What it is |
|---|---|
| **Object-Z** | Z notation (set theory + predicate logic) extended with classes and inheritance |
| **UML** | standard graphical notation; its diagrams have defined meanings |
| **OO Petri nets** | models of concurrent behaviour with objects and message passing |
| **Algebraic specification** | defines abstract data types by equations, e.g. `pop(push(s, x)) = s` |

In industry, UML (often sketched informally) is by far the most common. Mathematical models appear where
errors are very costly: railways, aviation, chip design.

## UML class diagrams

A class is a box with three parts: name, attributes, operations. Visibility: `+` public, `-` private,
`#` protected, `~` package.

```
┌───────────────────────┐
│       Employee        │
├───────────────────────┤
│ - name: String        │
│ - salary: double      │
├───────────────────────┤
│ + raise(pct: double)  │
│ + getName(): String   │
└───────────────────────┘
```

Relationships, from weakest to strongest:

| Relationship | Arrow | Meaning | Java |
|---|---|---|---|
| Dependency | `- - - >` | uses temporarily | a parameter or local variable |
| Association | `───>` | knows about, long term | a field |
| Aggregation | `◇───` | whole/part, the parts can live alone | `List<Employee>` in a `Department` |
| Composition | `◆───` | whole/part, the parts die with the whole | `List<Room>` created inside a `House` |
| Inheritance | `───▷` | is-a (generalisation) | `extends` |
| Realisation | `- - -▷` | implements a contract | `implements` |

Multiplicity sits at the line ends: `1`, `0..1`, `*`, `1..*`. For example, a `Department 1 ◇── * Employee`.

Other common UML diagrams: **use case** (who does what with the system), **sequence** (messages between
objects over time), **state machine** (states and transitions) and **activity** (a flowchart with parallel paths).

## Design patterns

A **design pattern** is a named, reusable solution to a recurring design problem. It is a shape, not a
library. The 1994 "Gang of Four" catalogue sorts them into three families:

| Family | Problem it addresses | Examples |
|---|---|---|
| **Creational** | how objects are created | Singleton, Factory Method, Abstract Factory, Builder, Prototype |
| **Structural** | how classes and objects are composed | Adapter, Bridge, Composite, Decorator, Facade, Proxy |
| **Behavioural** | how objects interact and share responsibility | Observer, Strategy, Template Method, Command, State, Iterator, Visitor |

You have already used two: **Template Method** (lesson 3) and **Visitor** (double dispatch). The
`AuditedAccount` in lesson 1 was a **Decorator**.

### Factory: hide which class gets created

```java
interface Notifier { void send(String msg); }
class EmailNotifier implements Notifier { public void send(String m) { System.out.println("email: " + m); } }
class SmsNotifier implements Notifier { public void send(String m) { System.out.println("sms: " + m); } }

static Notifier notifierFor(String channel) {      // callers never write 'new EmailNotifier()'
    return switch (channel) {
        case "email" -> new EmailNotifier();
        case "sms"   -> new SmsNotifier();
        default -> throw new IllegalArgumentException("unknown channel " + channel);
    };
}
```

Strictly, this static method is a **simple factory**. The Gang of Four **Factory Method** puts the
creation step in an overridable method instead: an abstract `Notifier createNotifier()` in a base class,
and each subclass returns its own kind. Both hide the concrete class from the caller.

### Singleton: exactly one instance

```java
enum AppConfig {                   // the simplest thread-safe Singleton in Java
    INSTANCE;
    private final Map<String, String> values = new HashMap<>();
    String get(String key) { return values.get(key); }
}
```

Use Singletons sparingly. They are global state in disguise, and they make testing harder. Passing the object
in (dependency injection) is usually better.

### Strategy: swap an algorithm at run time

```java
interface Discount { double apply(double price); }
record Checkout(Discount discount) {
    double total(double price) { return discount.apply(price); }
}
var student = new Checkout(p -> p * 0.8);     // a lambda is a strategy
var none    = new Checkout(p -> p);
```

### Observer: notify everyone who is interested

```java
class Thermometer {
    private final List<Consumer<Double>> listeners = new ArrayList<>();
    void subscribe(Consumer<Double> l) { listeners.add(l); }
    void update(double t) { listeners.forEach(l -> l.accept(t)); }
}
```

Swing's `addActionListener` (week 1) is the Observer pattern.

## When **not** to use a pattern

A pattern adds names and indirection. Use one when the problem it solves is actually present, for example
when you really have several interchangeable algorithms. Ten classes where two would do is a design smell too.

## Summary

- Formal models (Object-Z, UML, Petri nets, algebraic specs) describe designs precisely. UML dominates in practice.
- Class diagrams: boxes with name, attributes and operations. Relationships run dependency < association < aggregation < composition, plus inheritance and realisation.
- Pattern families: creational, structural, behavioural.
- Factory Method hides creation. Singleton gives one instance (sparingly). Strategy swaps algorithms. Observer broadcasts changes.
