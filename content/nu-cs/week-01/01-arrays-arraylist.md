---
id: w01-01-arrays-arraylist
title: "Arrays and ArrayList: fixed size versus growable lists"
week: 1
order: 1
minutes: 40
objectives:
  - choose between an array and an ArrayList for a job
  - add, find and remove ArrayList elements without skipping any
  - explain autoboxing and why Integer values are compared with equals()
  - compute sum, average and product in one pass
sources:
  - {id: nu-ccprgg2l, scope: "Intermediate-Course Outline.pdf (week 1: arrays and ArrayList review)"}
  - {id: nu-ccprgg2l, scope: "Week 4/ArrayListActivity/Prog/src/ArrayListActivity.java"}
  - {id: nu-ccprgg2l, scope: "Week 5/dynamicDeleteArray.java, deleteArray2.java, SumAvePro.java"}
verified: false
---
# Arrays and ArrayList: fixed size versus growable lists

Intermediate Programming starts with a review of the fundamentals. Collections are the part
that matters most later. Almost every program you write keeps a group of values somewhere. Java gives you two
basic tools: the **array** and the **ArrayList**.

## Arrays: fixed size, any element type

An array has a length that is set when you create it, and the length never changes.

```java
int[] scores = new int[5];          // five ints, all 0
String[] names = {"Ana", "Ben"};    // length 2, from the values
scores[0] = 90;
System.out.println(scores.length);  // 5  (a field, not a method)
```

- Indexes run from `0` to `length - 1`. Index `length` throws `ArrayIndexOutOfBoundsException`.
- An array can hold primitives (`int`, `double`) directly. This makes it compact and fast.
- To "delete" an element from an array you must build a new, shorter array and copy the kept values.
  The `deleteArray2.java` exercise in week 5 does exactly this by hand.

## ArrayList: a list that grows and shrinks

`ArrayList<E>` (in `java.util`) wraps an array and resizes it for you.

```java
import java.util.ArrayList;
import java.util.List;

List<Integer> groups = new ArrayList<>();
groups.add(15);            // append
groups.add(0, 7);          // insert at index 0
int first = groups.get(0); // read
groups.set(1, 30);         // replace
groups.size();             // number of elements (a method, not a field)
groups.contains(30);       // true / false
```

Declare the variable as `List<Integer>` and create an `ArrayList<>()`. Code that only needs "a list" then
works with any list type.

## Autoboxing: why `Integer` is not `int`

An ArrayList holds **objects** only. When you `add(15)`, Java wraps the `int` in an `Integer` object. This is
called **autoboxing**. `get` unwraps it again (**unboxing**).

Two traps follow from this:

1. **`==` on two `Integer` objects compares identity, not value.** Java caches small values
   (-128 to 127), so `==` seems to work in tests and then fails for `1000`. Compare with `equals()`, or
   unbox one side to `int` first.
2. **The boxed type must match.** `list.contains(x)` uses `equals()`, and `Integer.equals` is false for a
   `Short` or `Long`, even with the same number. If you read the value with `nextShort()`, it boxes to a
   `Short`, and `contains` on a `List<Integer>` never finds it. Read with `nextInt()`, or convert first.

```java
List<Integer> xs = new ArrayList<>(List.of(1000, 1000));
System.out.println(xs.get(0) == xs.get(1));       // false: two different objects
System.out.println(xs.get(0).equals(xs.get(1)));  // true: same value
short s = 15;
System.out.println(List.of(15).contains(s));      // false: Short is not Integer
```

## Removing while you loop

`remove` has two overloads, and the argument type picks one:

| Call | Meaning |
|---|---|
| `list.remove(2)` | remove the element **at index 2** (`int` argument) |
| `list.remove(Integer.valueOf(2))` | remove the first element **equal to 2** |

Removing inside an index loop shifts the later elements left by one. If you then do `x++`, you skip the
element that moved into position `x`. The course's `dynamicDeleteArray.java` fixes this with `x--` after
each removal. Two clearer ways to do it:

```java
// 1. walk backwards: removals never move elements you have not visited yet
for (int i = list.size() - 1; i >= 0; i--) {
    if (list.get(i) == target) list.remove(i);   // target is an int, so get(i) unboxes
}

// 2. let the library do it (Java 8+)
list.removeIf(v -> v == target);
```

Never remove with a for-each loop (`for (int v : list)`). It usually throws `ConcurrentModificationException`, and when it does not (a removal just before the last element), it silently skips an element.

## One pass: sum, average, product

```java
int[] xs = {4, 8, 15, 16};
long sum = 0, product = 1;
for (int v : xs) { sum += v; product *= v; }
double average = (double) sum / xs.length;   // cast first, or you get integer division
```

Two details:

- `sum / xs.length` with two ints drops the fraction. Cast one side to `double`.
- A product grows fast. Use `long` (or `BigInteger`) when it can pass about 2.1 billion, the `int` limit.

## Choosing

| Need | Use |
|---|---|
| Size known and fixed, many primitives, speed | `int[]`, `double[]` |
| Size changes, insert/remove, library methods | `List<Integer>` / `ArrayList` |
| Fixed list of constants | `List.of(...)` (immutable) |

## Summary

- Arrays have a fixed length and can hold primitives. ArrayLists resize and hold objects only.
- Autoboxing wraps `int` in `Integer`. Compare boxed values with `equals()`, and match the boxed type.
- `remove(int)` removes by index, `remove(Object)` by value. Loop backwards or use `removeIf` to remove safely.
- Cast to `double` before dividing to get a real average.
