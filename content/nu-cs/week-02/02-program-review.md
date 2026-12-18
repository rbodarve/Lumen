---
id: w02-02-program-review
title: "Reviewing your own programs: correctness, input, structure"
week: 2
order: 2
minutes: 40
objectives:
  - review a short program for correctness, input handling, naming and structure
  - "spot the classic small bugs: wrong input type, operator precedence, integer division, unescaped user regex"
  - pull logic out of main into small methods with clear inputs and outputs
  - check a method with a few hand-picked test cases, including edge cases
sources:
  - {id: nu-ccprgg2l, scope: "Week 13/Program Compilation.pdf: Programs 1-8 (sum/average/product, leap year, distance, array delete, regex replacer, OOP, Swing dorm form, CV)"}
verified: false
---
# Reviewing your own programs: correctness, input, structure

At the end of the term the class collected its programs in one document: sum/average/product, leap year,
distance between points, array deletion, a regex replacer, an OOP version and a Swing form. Re-reading
old code is one of the fastest ways to improve. You know what the program should do, so you can focus on
**how** it does it. This lesson gives you a checklist and applies it to programs of that kind.

## A five-question review checklist

1. **Correct?** Does it give the right answer for normal input **and** for edge cases (0, negative, empty, huge)?
2. **Input?** Does it read the right type, and does it survive bad input?
3. **Names?** Do classes start with a capital (`LeapYear`, not `leapYear`), and do variables say what they hold?
4. **Structure?** Is the logic in a method with parameters and a return value, or buried in `main` between prints?
5. **Tested?** Can you show three or four input/output pairs that prove it works?

## Example 1: read the type you mean

```java
double x = myObj.nextInt();   // works, but rejects 2.5 and silently promises "double"
```

If the program is about real numbers, read them with `nextDouble()`. If only whole numbers make sense,
declare `int`. The mismatch hides intent, and it makes `"2.5"` throw an `InputMismatchException`.

## Example 2: precedence in the leap-year rule

The rule: divisible by 400, or divisible by 4 but not by 100.

```java
if (year % 400 == 0 || year % 4 == 0 & year % 100 != 0)
```

This happens to be correct: `&` binds tighter than `||`, just as `&&` does. But `&` is the **non-short-circuit**
operator (both sides always run), and readers must remember the precedence table. Write what you mean:

```java
static boolean isLeap(int year) {
    return year % 400 == 0 || (year % 4 == 0 && year % 100 != 0);
}
```

The edge cases are the whole point: 2024 (leap), 2023 (not), 1900 (divisible by 100, **not** leap), 2000
(divisible by 400, leap). A version that only checks `% 4` passes 2024 and 2023, then fails on 1900.

## Example 3: use the library

```java
double d = Math.sqrt(Math.pow(x2 - x1, 2) + Math.pow(y2 - y1, 2));
// or: double d = Math.hypot(x2 - x1, y2 - y1);  // same result, shorter, avoids overflow for huge values
```

Before writing a formula, check whether `Math` (or `String`, `Arrays`, `Collections`) already has it.

## Example 4: user input inside a regex

A "character replacer" that compiles whatever the user typed as a pattern breaks on input like `.`, `*` or
`(`. Each of these means something in regex: `.` replaces **every** character, and `(` throws
`PatternSyntaxException`. If the user means literal text, quote it:

```java
String result = text.replace(target, replacement);                       // plain text, no regex at all
// or: String result = text.replaceAll(Pattern.quote(target), Matcher.quoteReplacement(replacement));
```

`Matcher.quoteReplacement` matters too: in a replacement, `$1` means "group 1", and a lone `$` throws.

## Example 5: integer division and units

`sum / 3` is fine when `sum` is a `double`. When `sum` is an `int`, `sum / 3` truncates: 10 / 3 is 3.
The safe habit is to write `sum / 3.0`, or to cast. The same care applies to units. Name variables
`distanceMeters` or `priceCentavos` when a number could mean several things.

## Restructure: logic in methods, I/O at the edges

```
 main:  read input  ──►  pure method (no Scanner, no println)  ──►  print result
```

```java
import java.util.Scanner;

public class SumAvgProduct {
    record Stats(double sum, double average, double product) {}

    static Stats stats(double... xs) {                 // pure: same input, same output, no I/O
        double sum = 0, product = 1;
        for (double x : xs) { sum += x; product *= x; }
        return new Stats(sum, sum / xs.length, product);
    }

    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        System.out.print("Enter three numbers: ");
        Stats s = stats(in.nextDouble(), in.nextDouble(), in.nextDouble());
        System.out.printf("sum=%.2f average=%.2f product=%.2f%n", s.sum(), s.average(), s.product());
    }
}
```

The pure method is easy to test: `stats(1, 2, 3)` must give 6, 2 and 6. You never need to type at a prompt
to check it. The same split made the Swing form in lesson 1 testable.

## Summary

- Review with five questions: correct, input, names, structure, tested.
- Read the type you mean. Make precedence explicit with `&&` and parentheses. Use `Math.hypot` and other library methods.
- Quote user text before using it as a regex or replacement, or use plain `String.replace`.
- Put logic in pure methods and keep I/O in `main`, then test the methods with edge cases.
