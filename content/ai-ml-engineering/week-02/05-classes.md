---
id: w02-05-classes
title: "Classes and objects"
week: 2
order: 5
minutes: 45
objectives:
  - define a class with __init__, attributes and methods
  - explain the role of self
  - give objects a readable text form with __str__ / __repr__
  - use dataclasses for classes that mainly hold data
  - recognise when a class helps, and when plain functions and dicts are enough
sources:
  - {id: think-python-3e, scope: "Chapter 14 Classes and Functions (14.1-14.6: programmer-defined types, attributes, mutability, copying, pure functions)"}
  - {id: python-tutorial-312, scope: "Section 9.3 A First Look at Classes", page: 79}
  - {id: python-tutorial-312, scope: "Section 9.5 Inheritance", page: 84}
verified: true
---
# Classes and objects

Every value in Python is an **object** with a type: `"hi"` is a `str` object with methods like `.upper()`.
A **class** lets you define your *own* types that bundle data together with the functions that work on it.
You'll use classes constantly in ML libraries: a PyTorch model, a scikit-learn classifier and a pandas
DataFrame are all objects, and you'll write model classes yourself in week 6.

## Defining a class

```python
class BankAccount:
    """A simple bank account."""

    def __init__(self, owner, balance=0.0):
        self.owner = owner          # attributes: data stored on each object
        self.balance = balance

    def deposit(self, amount):      # a method: a function that belongs to the class
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance += amount

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount
```

Using it:

```python
acct = BankAccount("Ada", 100)   # create an object (an "instance"); __init__ runs
acct.deposit(50)
acct.balance                     # 150
other = BankAccount("Alan")      # a separate object with its own balance (0.0)
```

- `class BankAccount:` defines the type; by convention class names use `CapitalWords`.
- `__init__` is the **constructor**: it runs when you create an object and sets up its attributes.
- Every method's first parameter is **`self`**, the object the method was called on. Python passes it
  automatically: `acct.deposit(50)` is really `BankAccount.deposit(acct, 50)`.
- `self.balance` means "the balance of *this* object". Without `self.`, a name would just be a local variable.

## A readable text form

Printing an object gives something unhelpful like `<__main__.BankAccount object at 0x7f...>`.
Define `__repr__` (for developers) and/or `__str__` (for users):

```python
    def __repr__(self):
        return f"BankAccount(owner={self.owner!r}, balance={self.balance:.2f})"
```

Now `print(acct)` shows `BankAccount(owner='Ada', balance=150.00)`. Methods with double underscores
("dunder" methods) let your objects work with Python's built-in operations; `__eq__` for `==` and
`__len__` for `len()` are others.

## Dataclasses: less boilerplate

Many classes mostly hold data. The `dataclasses` module writes `__init__`, `__repr__` and `__eq__` for you:

```python
from dataclasses import dataclass

@dataclass
class Point:
    x: float
    y: float

    def distance_to(self, other):
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5

p = Point(0, 0)
q = Point(3, 4)
p.distance_to(q)      # 5.0
p                     # Point(x=0, y=0)
Point(1, 2) == Point(1, 2)   # True: compares the fields
```

The `x: float` lines are **type hints**. They document what each field should hold (Python doesn't enforce
them). You'll see type hints all over modern code; the structured-output tools in week 9 are built on them.

## Your objects are mutable, so watch out for sharing

Like lists, instances of your own classes can be changed, and assignment shares them (aliasing).
Not every object is mutable: tuples, strings and numbers are immutable.

```python
a = Point(1, 1)
b = a
b.x = 99
a.x         # 99: a and b are the same object
```

Use `copy.copy(a)` when you need an independent object. Think Python chapter 14 also contrasts **pure
functions**, which return a new object and leave their input alone, with **modifiers**, which change the
object they're given. Pure functions are easier to reason about and test; prefer them unless changing
in place is the point (as with `deposit`).

## Inheritance, briefly

A class can **inherit** from another, reusing its code and adding or changing behaviour:

```python
class SavingsAccount(BankAccount):
    def __init__(self, owner, balance=0.0, rate=0.02):
        super().__init__(owner, balance)   # run the parent's setup
        self.rate = rate

    def add_interest(self):
        self.deposit(self.balance * self.rate)
```

`SavingsAccount` has `deposit` and `withdraw` for free. You'll see this pattern in PyTorch, where every
model inherits from `nn.Module`. Keep your own hierarchies shallow.

## When to use a class

Use a class when you have **data plus behaviour that belong together**, and you'll create many objects
of that kind. If you only need to group a few values, a dict, tuple or dataclass is enough. If you only
need behaviour, a plain function is enough. Don't make classes just because you can.

## Summary

- `class Name:` with `__init__(self, ...)` to set attributes; methods take `self` first.
- `obj.method(x)` passes `obj` as `self`; attributes are `self.name`.
- `__repr__` / `__str__` give readable output; dunder methods hook into built-in behaviour.
- `@dataclass` writes the boilerplate for data-holding classes; type hints document fields.
- Instances of your classes are mutable and can be aliased; inheritance reuses a parent class via `super()`.

**Read next:** Think Python chapter 14 and the Python Tutorial sections 9.3 and 9.5.
