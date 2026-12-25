---
id: w01-02-exceptions
title: "Exceptions: try, catch, finally, throws and your own exception classes"
week: 1
order: 2
minutes: 45
objectives:
  - read a stack trace and find the line that failed
  - catch specific exceptions in the right order, and know when not to catch
  - tell checked from unchecked exceptions, and use throws for checked ones
  - write a custom exception class and throw it
  - use try-with-resources and assert correctly
sources:
  - {id: nu-ccprgg2l, scope: "Week 4/(Exception Handling).pdf: what an exception is, built-in types, try/catch, multiple catches, finally, throws, custom exceptions, assertions"}
  - {id: nu-ccprgg2l, scope: "Week 4/ArrayListActivity/Prog/src/ArrayListActivity.java (InputMismatchException in a loop)"}
verified: false
---
# Exceptions: try, catch, finally, throws and your own exception classes

An **exception** is an event at run time that breaks the normal flow of a program. Examples: a file that does
not exist, input `"abc"` where a number was expected, division of an `int` by zero, or index 10 in a 5-element
array. A **syntax error** is different: the compiler finds it before the program runs.

## What happens when nobody catches it

```java
int a = 10, b = 0;
System.out.println(a / b);   // inside a method divide(), called from main
```

```
Exception in thread "main" java.lang.ArithmeticException: / by zero
    at Main.divide(Main.java:7)
    at Main.main(Main.java:3)
```

This list is the **stack trace**. Read it from the top:

1. The first line names the exception type and its message.
2. The first `at` line is where the exception happened (`Main.java:7`).
3. Each later line is the caller of the line above it.

Integer division by zero throws an exception. Floating-point division does not: `10.0 / 0` is `Infinity`.

## try and catch

Put the code that may fail in a `try` block. Put the reaction in a `catch` block.

```java
Scanner in = new Scanner(System.in);
try {
    int n = in.nextInt();                 // may throw InputMismatchException
    System.out.println(100 / n);          // may throw ArithmeticException
    System.out.println("done");           // skipped if a line above throws
} catch (InputMismatchException e) {
    System.out.println("Please type a whole number.");
} catch (ArithmeticException e) {
    System.out.println("Cannot divide by zero: " + e.getMessage());
}
System.out.println("End of program");     // runs in every case above
```

Rules:

- Only the **first** failing statement throws. The rest of the `try` block is skipped.
- Catch blocks are checked **in order**, and the first matching type wins. Put specific types before general
  ones. `catch (Exception e)` first would make the later blocks unreachable, and the compiler rejects that.
- Two types with the same handling can share a block: `catch (InputMismatchException | ArithmeticException e)`.
- After a failed `nextInt()`, the bad token is still in the Scanner. Call `in.nextLine()` in the catch block
  before you ask again, or the loop repeats forever.

## finally

A `finally` block runs whether the `try` succeeded, threw and was caught, or threw and was **not** caught.
Use it for cleanup that must always happen.

```java
try {
    work();
} finally {
    System.out.println("always printed");
}
```

## try-with-resources: cleanup without finally

Files, sockets and Scanners must be closed. Since Java 7 the preferred form is:

```java
try (BufferedReader r = Files.newBufferedReader(Path.of("data.txt"))) {
    System.out.println(r.readLine());
} catch (IOException e) {
    System.out.println("Could not read: " + e.getMessage());
}   // r.close() is called automatically, even after an exception
```

Any object that implements `AutoCloseable` can go in the parentheses.

## Checked and unchecked exceptions

| Kind | Superclass | Compiler forces you to handle it? | Examples |
|---|---|---|---|
| **Checked** | `Exception` (not Runtime) | Yes: catch it or declare `throws` | `IOException`, `FileNotFoundException`, `InterruptedException` |
| **Unchecked** | `RuntimeException` | No | `ArithmeticException`, `NullPointerException`, `NumberFormatException`, `ArrayIndexOutOfBoundsException` |
| **Error** | `Error` | No, and do not catch | `OutOfMemoryError`, `AssertionError` |

For a checked exception, the rule is **catch or specify**. A method either catches it, or lists it in its
header with `throws` so the caller must deal with it:

```java
static String firstLine(String file) throws IOException {
    try (var r = Files.newBufferedReader(Path.of(file))) {
        return r.readLine();
    }
}
```

Unchecked exceptions usually mean a bug: fix the code, do not catch the exception. Check `b != 0` before you divide.

## Your own exception classes

Some errors only make sense in your domain, for example a balance above a limit. Extend `Exception` for a
checked exception, or `RuntimeException` for an unchecked one. Pass the message to the parent constructor.

```java
class HighBalanceException extends Exception {
    HighBalanceException(double balance) {
        super("Balance " + balance + " is above the credit limit");
    }
}

class CustomerAccount {
    static final double LIMIT = 20_000;
    final double balance;
    CustomerAccount(double balance) throws HighBalanceException {
        if (balance > LIMIT) throw new HighBalanceException(balance);
        this.balance = balance;
    }
}
```

The caller catches `HighBalanceException` and shows `e.getMessage()`. The constructor never creates an
invalid account.

## Assertions

`assert condition : "message";` states something that must be true. If it is false, Java throws an `AssertionError`.

- Assertions are **off** by default. Run with `java -ea Main.java` to turn them on.
- Use them to catch your own logic errors during development. They also expose wrong beliefs: `assert n % 2 == 0 || n % 2 == 1`
  looks safe, but it fails for negative odd numbers, where `n % 2` is `-1`.
- Never use them to check user input. They may be off in production.

## Summary

- Read a stack trace top-down: type and message first, then the failing line, then its callers.
- Catch specific exceptions first. Clear the Scanner after bad input. Use `finally`, or better try-with-resources, for cleanup.
- Checked exceptions must be caught or declared with `throws`. Unchecked exceptions usually point to a bug.
- Custom exceptions extend `Exception` and pass a message to `super(...)`.
