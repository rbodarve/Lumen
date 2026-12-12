---
id: w01-04-regex
title: "Regular expressions in Java: Pattern, Matcher and validation"
week: 1
order: 4
minutes: 40
objectives:
  - read and write patterns with character classes, quantifiers and predefined classes
  - tell matches() (whole string) from find() (anywhere)
  - extract parts of a match with capture groups
  - escape backslashes correctly in Java string literals
sources:
  - {id: nu-ccprgg2l, scope: "Week 7/Java Regex.pdf: java.util.regex classes, Matcher and Pattern methods, character classes, quantifiers, metacharacters, examples"}
verified: false
---
# Regular expressions in Java: Pattern, Matcher and validation

A **regular expression** (regex) is a small pattern language for text. You use it to **validate** input
(is this a valid student number?), to **search** text (find every email), and to **split or replace**
(`split("\\s+")` from the last lesson).

## The API: `java.util.regex`

| Type | Role |
|---|---|
| `Pattern` | a compiled regex: `Pattern.compile("[0-9]+")` |
| `Matcher` | runs one pattern over one input: `pattern.matcher(text)` |
| `MatchResult` | interface for the result of a match (Matcher implements it) |
| `PatternSyntaxException` | thrown when the regex itself is malformed |

```java
Pattern p = Pattern.compile("[789]\\d{9}");
Matcher m = p.matcher("9953038949");
boolean ok = m.matches();                       // true

boolean quick = Pattern.matches("[789]\\d{9}", "9953038949");   // compile + match in one call
boolean viaString = "9953038949".matches("[789]\\d{9}");        // same, from String
```

Compile once and reuse the `Pattern` when you test many strings. The one-call forms compile every time.

## The building blocks

**Character classes**: one character from a set.

| Pattern | Matches |
|---|---|
| `[abc]` | a, b or c |
| `[^abc]` | any character except a, b, c |
| `[a-zA-Z]` | any letter (a range) |
| `[a-d[m-p]]` | union: a-d or m-p |
| `[a-z&&[def]]` | intersection: d, e or f |

**Predefined classes**:

| Pattern | Same as |
|---|---|
| `.` | any character (except a line break, by default) |
| `\d` / `\D` | digit `[0-9]` / non-digit |
| `\s` / `\S` | whitespace / non-whitespace |
| `\w` / `\W` | word character `[a-zA-Z_0-9]` / non-word |
| `\b` | word boundary (a position, not a character) |

**Quantifiers**: how many times the item before them repeats.

| Pattern | Meaning |
|---|---|
| `X?` | 0 or 1 |
| `X*` | 0 or more |
| `X+` | 1 or more |
| `X{n}` | exactly n |
| `X{n,}` | n or more |
| `X{n,m}` | between n and m, **inclusive** |

Some notes describe `X{y,z}` as "at least y but less than z times". The Java documentation says **at most z**:
`"a{2,3}"` matches `aaa`.

**Anchors and groups**: `^` start, `$` end, `( )` group, `|` or. `(ab)+` repeats the pair `ab`.

## The backslash rule

In a regex, `\d` means digit. In a Java string literal, `\` starts an escape such as `\n`. So the regex
`\d` must be written `"\\d"` in Java source. A literal dot is the regex `\.`, written `"\\."` in Java.
To match one real backslash you need `"\\\\"`.

## matches() vs find()

- `matches()` succeeds only if the pattern covers the **whole** input. `"[0-9]{6}"` rejects `"1234567"`.
- `find()` looks for the **next** place where the pattern occurs **anywhere**. Call it in a loop to
  visit every occurrence.

```java
Matcher m = Pattern.compile("\\d+").matcher("room 510, floor 4, seat 12");
while (m.find()) {
    System.out.println(m.group() + " at " + m.start() + "-" + m.end());
}
// 510 at 5-8, 4 at 16-17, 12 at 24-26
```

`group()` is the matched text, `start()` its first index and `end()` one past its last index.

## Capture groups: pull parts out

Parentheses capture. `group(1)`, `group(2)`... return each part. `groupCount()` says how many groups the pattern has.

```java
Matcher m = Pattern.compile("(\\d{4})-(\\d{2})-(\\d{2})").matcher("due 2026-12-12");
if (m.find()) {
    int year = Integer.parseInt(m.group(1));   // 2026
}
```

Named groups read better: `(?<year>\\d{4})`, then `m.group("year")`.

## Typical validations

| Rule | Regex (as a Java string) |
|---|---|
| exactly 6 letters or digits | `"[a-zA-Z0-9]{6}"` |
| 10 digits starting with 7, 8 or 9 | `"[789]\\d{9}"` |
| password: 8+ chars, at least one digit and one letter | `"(?=.*\\d)(?=.*[a-zA-Z]).{8,}"` |
| simple email check | `"[\\w.+-]+@[\\w-]+(\\.[\\w-]+)+"` |

The password row uses **lookaheads** `(?=...)`: "somewhere ahead there is...". Each one checks a
condition without consuming characters. Real email validation is famously hard. For sign-up forms, use
a simple check and send a confirmation email.

## Summary

- `Pattern` compiles, `Matcher` runs. Use `matches()` for the whole string and `find()` for each occurrence.
- Classes `[...]`, predefined `\d \s \w`, quantifiers `? * + {n,m}`, anchors `^ $`, groups `( )`.
- Double every regex backslash in Java source: `"\\d"`, `"\\."`.
- Use capture groups (`group(1)` or named groups) to extract the parts you need.
