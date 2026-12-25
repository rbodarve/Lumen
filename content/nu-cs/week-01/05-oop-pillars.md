---
id: w01-05-oop-pillars
title: "Objects and classes: encapsulation, inheritance and polymorphism"
week: 1
order: 5
minutes: 45
objectives:
  - describe an object by its state and behaviour, and write the class for it
  - encapsulate fields behind methods that keep the object valid
  - build a subclass with extends and super, and override a method with @Override
  - explain dynamic dispatch, and tell overloading from overriding
sources:
  - {id: nu-ccprgg2l, scope: "Week 7/OOPR211_Module-10-1.pdf: encapsulation, inheritance, polymorphism, objects and classes (Bicycle example)"}
  - {id: nu-ccprgg2l, scope: "Week 7/oopOldPrograms/src/oopoldprograms/oopSumAveProd.java (an old procedural program rewritten with a class)"}
verified: false
---
# Objects and classes: encapsulation, inheritance and polymorphism

Until now your programs were a `main` method full of variables. Object-oriented programming (OOP) groups
data with the code that works on it. This lesson is a first pass. The OOP subject (weeks 2-3) goes deeper
into abstraction, interfaces and design patterns.

## Objects and classes

A real-world object has **state** and **behaviour**. A bicycle's state is its gear, cadence and speed. Its
behaviour is changing gear, speeding up and braking. A **class** is the blueprint, and each **object**
(instance) is built from it with `new`.

```java
class Bicycle {
    int gear = 1, speed = 0;                        // state: fields
    void speedUp(int by) { speed += by; }           // behaviour: methods
    void brake(int by)   { speed -= by; }
}

Bicycle a = new Bicycle();   // two independent objects
Bicycle b = new Bicycle();
a.speedUp(10);               // a.speed is 10, b.speed is still 0
```

## Encapsulation: protect the state

The class above lets anyone write `a.speed = -500`. **Encapsulation** makes fields `private`. Other code
can then change the state only through methods, and those methods keep it valid.

```java
class Bicycle {
    private int speed;                                  // hidden
    public int getSpeed() { return speed; }             // read access
    public void brake(int by) {
        if (by < 0) throw new IllegalArgumentException("by must be >= 0");
        speed = Math.max(0, speed - by);                // speed can never go negative
    }
}
```

The benefit is more than "getters and setters". The class guarantees a rule (speed ≥ 0), so no other code
needs to check it. You can also change the inside later (for example, store km/h instead of m/s) without
breaking callers.

Access levels: `private` (this class only), no keyword (same package), `protected` (package + subclasses),
`public` (everyone).

For plain data carriers, Java 16+ has **records**, which are immutable and short to write:
`record Point(int x, int y) {}`. Records give you the constructor, accessors, `equals`, `hashCode` and `toString`.

## Inheritance: build on an existing class

A **subclass** (child) `extends` a **superclass** (parent). It inherits the parent's fields and methods,
and it can add new ones.

```java
class Person {
    protected final String name;
    Person(String name) { this.name = name; }
    String describe() { return name; }
}

class Employee extends Person {
    private final double salary;
    Employee(String name, double salary) {
        super(name);                 // build the Person part first (see the note below)
        this.salary = salary;
    }
    @Override
    String describe() { return super.describe() + " earns " + salary; }
}
```

- `super(...)` must run before any code that uses `this`. Before Java 25 it had to be the first statement;
  Java 25 allows plain statements before it, such as argument checks.
- Java has **single inheritance** of classes: one `extends`. A class can implement many **interfaces**.
- Use inheritance only for a true **is-a** relation. An Employee *is a* Person. A Car *has an* Engine,
  so the Car keeps an Engine in a field. This is called **composition**.

## Polymorphism: one call, many behaviours

A parent-type variable can refer to a child object (**upcasting**). The method that runs depends on the
**object's** class at run time, not on the variable's type. This is called **dynamic dispatch**.

```java
Person p = new Employee("Ana", 30_000);   // upcast
System.out.println(p.describe());         // "Ana earns 30000.0": Employee's version runs

List<Person> people = List.of(new Person("Ben"), new Employee("Cy", 25_000));
for (Person x : people) System.out.println(x.describe());   // each object picks its own describe()
```

The loop above needs no `if (x is an Employee)`. Adding a new subclass later needs no change to the loop.
That is the practical value of polymorphism.

## Overloading vs overriding

| | Overloading | Overriding |
|---|---|---|
| What | same name, **different parameters**, in one class | subclass replaces a parent method with the **same signature** |
| Chosen | at **compile time**, from argument types | at **run time**, from the object's class |
| Example | `print(int)`, `print(String)` | `Employee.describe()` replaces `Person.describe()` |

Always write `@Override` on overriding methods. If you misspell the name or change the parameters, the
compiler then reports an error. Without it, you silently get a new, unrelated method.

## Summary

- A class is a blueprint of state (fields) and behaviour (methods). Objects are independent instances.
- Encapsulation means private fields plus methods that keep the object valid. Records suit plain data.
- `extends` + `super(...)` builds a subclass. Inherit only for is-a; otherwise use composition.
- Polymorphism: a parent-type variable calls the child's override at run time. Mark overrides with `@Override`.
