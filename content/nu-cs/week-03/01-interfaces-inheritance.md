---
id: w03-01-interfaces-inheritance
title: "Interface inheritance vs implementation inheritance"
week: 3
order: 1
minutes: 45
objectives:
  - explain the difference between inheriting a contract (interface) and inheriting code (class)
  - write an interface with abstract, default and static methods, and implement several interfaces
  - choose between an interface, an abstract class and composition for a design
  - recognise the fragile base class problem
sources:
  - {id: nu-ccobjprg, scope: "Week 2/Module 1 Introduction to OOP.pdf; Week 2/Module 2 Encapsulation.pdf (BankAccount example)"}
  - {id: nu-ccobjprg, scope: "Week 3/Module 3 Inheritance.pdf: 3.1 interface inheritance, implementation inheritance"}
  - {id: nu-ccobjprg, scope: "Week 3/LRTMRT.java (a larger class-based program)"}
verified: false
---
# Interface inheritance vs implementation inheritance

The OOP subject revisits the four pillars from week 1. It sharpens one distinction that changes how you
design: a class can inherit a **contract** (what it promises to do), or it can inherit **code** (how
something is done). Java separates them clearly: `implements` an interface, `extends` a class.

## Interface inheritance: a contract

An **interface** lists methods a type promises to provide. It holds no instance state. Any class that
`implements` it must provide those methods, or be abstract.

```java
interface Payable {
    double amountDue();                         // abstract: every Payable must say how much it owes
    default String receipt() {                  // default: shared code, can be overridden
        return String.format("Due: %.2f", amountDue());
    }
    static double total(List<? extends Payable> items) {   // static: a helper that belongs to the interface
        return items.stream().mapToDouble(Payable::amountDue).sum();
    }
}

record Invoice(double amount) implements Payable {
    public double amountDue() { return amount; }
}

class Employee implements Payable, Comparable<Employee> {   // many interfaces at once
    private final String name; private final double salary;
    Employee(String name, double salary) { this.name = name; this.salary = salary; }
    public double amountDue() { return salary / 12; }
    public int compareTo(Employee o) { return name.compareTo(o.name); }
}
```

Code that needs "something that can be paid" depends only on `Payable`:

```java
double owed = Payable.total(List.of(new Invoice(500), new Employee("Ana", 360_000)));   // 30500.0
```

An invoice and an employee share **no** code and no parent class. They are still interchangeable where it
matters. This is **loose coupling**: the payroll code knows the contract, not the classes.

## Implementation inheritance: reusing code

`extends` gives the subclass the parent's fields and method **bodies**:

```java
abstract class Account {
    protected double balance;
    void deposit(double amt) { if (amt <= 0) throw new IllegalArgumentException(); balance += amt; }
    abstract double monthlyFee();               // each kind decides its own fee
}

class SavingsAccount extends Account {
    double monthlyFee() { return balance < 10_000 ? 50 : 0; }
}
```

`SavingsAccount` reuses `deposit` without writing it again. That is the benefit. The cost is **tight coupling**:
the subclass depends on how the parent works inside, not only on what it promises.

## The fragile base class problem

Suppose `Account` later changes `deposit` to call a new method `log()`, and a subclass already had its
own unrelated `log()` method. The subclass's version now overrides the new call by accident. Or a parent
method that used to call `deposit` internally stops doing so, and a subclass that relied on that breaks.
Subclasses depend on parent internals, so harmless-looking parent changes can break them. This is the
**fragile base class** problem.

The usual advice is **"prefer composition over inheritance"**: hold an object and delegate to it.

```java
interface Depositable { void deposit(double amt); }

class AuditedAccount implements Depositable {
    private final Depositable inner;            // has-a, not is-a
    AuditedAccount(Depositable inner) { this.inner = inner; }
    public void deposit(double amt) { System.out.println("deposit " + amt); inner.deposit(amt); }
}
```

## Interface, abstract class or composition?

| You need... | Use |
|---|---|
| unrelated classes to be usable in the same place | an **interface** |
| a family of closely related classes sharing state and code, with a few varying steps | an **abstract class** |
| to reuse behaviour without a true is-a relation | **composition** (a field + delegation) |
| a type to play several roles (`Payable`, `Comparable`) | several **interfaces**; a class can only `extend` one class |

Since Java 8, interfaces can carry `default` methods. That narrows the gap with abstract classes, but
interfaces still cannot hold instance fields or constructors.

## Summary

- Interface inheritance = sharing a contract. Implementation inheritance = sharing code and coupling to it.
- Interfaces may have abstract, `default` and `static` methods. A class can implement many interfaces.
- Subclasses depend on parent internals: the fragile base class problem. Prefer composition when "is-a" is doubtful.
- Pick an interface for roles, an abstract class for close families with shared state, and composition for reuse.
