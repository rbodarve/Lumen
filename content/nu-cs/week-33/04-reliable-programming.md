---
id: w33-04-reliable-programming
title: "Reliable programming: less complexity, validated input, managed failure"
week: 33
order: 4
minutes: 40
objectives:
  - name the three reliability techniques and the four kinds of program complexity
  - apply the single responsibility principle and guard clauses to existing code
  - write input validation that states its rules and test it against the rules, including the edge cases
  - plan failure management with exceptions, auto-save, activity logs and checks on external services
sources:
  - {id: nu-ccsfen2l, scope: "Week 8/Reliable Programming.pdf (fault avoidance, input validation, failure management; coupling and the four complexity types; complexity reduction guidelines; single responsibility and the DeviceInventory example; Program 8.1/8.2 agecheck with nested ifs and guards; deep inheritance; design patterns and Observer; refactoring and code smells; input validation rules, methods and Program 8.3 namecheck; number checking; exceptions, auto-save, activity logging, external services and Program 8.5)"}
verified: false
---
# Reliable programming: less complexity, validated input, managed failure

Syllabus week 8 is coding best practices, and the Week 8 folder holds Sommerville's chapter on reliable programming. It gives three techniques that any team can apply: avoid faults, validate input, and manage failures. This lesson walks through each one and then tests one of the deck's own examples against the rules it states.

## Fault avoidance: fight complexity

Most faults come from complexity. Programs become complex when there are many relationships between their parts. The number of relationships is called **coupling**. Dynamic relationships, such as which function calls which, are harder to follow than static ones, such as which class contains which.

The deck names four kinds of complexity, each with its own remedies:

| Complexity | Guideline |
|---|---|
| reading | meaningful names; delete unused code, even commented-out code |
| structural | functions do one thing with no side effects; one responsibility per class; shallow inheritance; no threads unless needed |
| data | interfaces and abstract data types; no data aliases |
| decision | avoid deep nesting and complex conditions |

Two of these guidelines deserve a closer look.

**Single responsibility.** A class should have one reason to change. Bob Martin's version is easier to apply: gather together the things that change for the same reasons, and separate the things that change for different reasons. In the deck's example, adding a print method to an inventory class gives the class a second reason to change (the report layout). The fix is a separate report class.

**Guard clauses.** The deck's `agecheck` computes an insurance multiplier with if statements nested three deep. The rewrite tests each case at the top level and returns at once. The two versions give the same result for every input, but the second one reads as a list of rules. Neither version checks its input, though: an age of −3 gets the young-driver multiplier. That is the next technique.

Deep inheritance hierarchies also add coupling: to change a class you must read all its superclasses and check all its subclasses. **Design patterns** such as Observer (one model, many views that update when it changes) reduce complexity by reusing a known structure. **Refactoring** reduces complexity without changing behaviour. It starts from code smells: large classes, long functions, duplicated code, meaningless names and unused code.

## Input validation

User input is the most common cause of database pollution, and deliberately bad input is how many attacks begin. So every input field needs written rules, and code that rejects input that breaks them. The deck lists four ways to implement the rules: framework validators, type coercion (`int()` fails on non-digits), comparison with a list of allowed values, and regular expressions.

The deck's rules for a name field:

1. between 2 and 40 characters;
2. letters, including accented letters, plus hyphen and apostrophe as the only separators;
3. starts with a letter.

Its `namecheck` uses the pattern `^[a-zA-Z][a-zA-Z-']{1,39}$` and then rejects a name that contains two quotes or a double hyphen. Testing it against its own rules shows four gaps:

| Input | `namecheck` | By the rules |
|---|---|---|
| "Peña", "José" | rejected | allowed: accented letters |
| "Ana" plus a newline | accepted | not allowed: newline is not a letter |
| "A-" | accepted | doubtful: ends with a separator |
| "D'Arcy-O'Neil" | rejected | allowed: letters with hyphen and apostrophes |

The first gap comes from `[a-zA-Z]`, which covers only unaccented letters. That matters a lot for Filipino names with ñ. The second comes from `$`, which in Python's `re` also matches just before a final newline. `re.fullmatch` avoids that. The fourth comes from the extra check `'.*'`, which the code adds on purpose to stop quoted strings such as malicious code. It also rejects every real name with two apostrophes, which the deck's rules allow. The rules also leave out spaces, so a surname like "Dela Cruz" is rejected. That may be the intended rule, but the team should decide it on purpose.

**Number checking** goes beyond the range. A meter reading should be at least the previous reading and close to the user's normal consumption. A check like that also limits the damage an intruder can do with stolen credentials.

## Failure management

Assume the program will fail anyway, and limit the harm:

- **exceptions**: catch failures and leave the system in a safe state, for example by closing files cleanly;
- **activity logging and auto-save**: save the user's changes every few minutes and log their actions, so their work can be rebuilt after a crash;
- **external services**: always check the return code, and if possible check that the result makes sense, because you cannot see inside the service.

```python
import re

NAME = re.compile(r"[^\W\d_](?:[^\W\d_]|[-'](?=[^\W\d_]))*")

def namecheck(s):
    return 2 <= len(s) <= 40 and NAME.fullmatch(s) is not None
```

In Python, `[^\W\d_]` matches any Unicode letter. The lookahead `(?=...)` allows a hyphen or apostrophe only before a letter. That one rule rejects a trailing separator, a double hyphen and two separators in a row.
