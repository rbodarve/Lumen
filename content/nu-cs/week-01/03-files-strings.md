---
id: w01-03-files-strings
title: "Text files and string handling: readers, writers and String methods"
week: 1
order: 3
minutes: 40
objectives:
  - read a text file line by line with BufferedReader, and with the shorter Files methods
  - write and append to a text file
  - search, split, replace and build strings with the right String/StringBuilder methods
  - name the character encoding explicitly
sources:
  - {id: nu-ccprgg2l, scope: "Week 4/(FileStringManipulation).pdf: Reader/Writer, FileReader, FileWriter, BufferedReader, BufferedWriter, assessment tasks"}
verified: false
---
# Text files and string handling: readers, writers and String methods

Programs keep data between runs in files. This lesson reads and writes **text** files, then covers the
String methods you need to work with what you read.

## The class family

`java.io` has two abstract base classes for text:

| Base class | Core methods | File version | Buffered version (faster, line-aware) |
|---|---|---|---|
| `Reader` | `read()`, `read(char[])`, `skip`, `close` | `FileReader` | `BufferedReader` with `readLine()` |
| `Writer` | `write(int / char[] / String)`, `close` | `FileWriter` | `BufferedWriter` with `newLine()` |

The **buffered** classes collect characters in memory and touch the disk in large blocks. They wrap a plain
reader or writer: `new BufferedReader(new FileReader("data.txt"))`.

## Reading line by line

```java
try (BufferedReader r = new BufferedReader(new FileReader("names.txt", StandardCharsets.UTF_8))) {
    String line;
    while ((line = r.readLine()) != null) {     // null means end of file
        System.out.println(line);
    }
} catch (IOException e) {
    System.out.println("Could not read the file: " + e.getMessage());
}
```

- `readLine()` returns the line **without** the line break, or `null` at the end.
- `FileReader` alone has `read()`, which returns one character as an `int`, or `-1` at the end.
- Always pass the **encoding**. With no charset argument, older Java versions use the operating system's
  default. Since Java 18 the default is UTF-8, but naming it keeps your code correct on every version.

## The short modern way: `java.nio.file.Files`

For small and medium files, one call does the whole job:

```java
Path p = Path.of("names.txt");
List<String> lines = Files.readAllLines(p);           // UTF-8 by default
String all = Files.readString(p);
Files.writeString(p, "Ana\nBen\n");                    // create or overwrite
Files.writeString(p, "Cy\n", StandardOpenOption.APPEND);
```

Use `BufferedReader` for very large files that you process one line at a time. Use `Files` for everything else.

## Writing and appending

```java
try (BufferedWriter w = new BufferedWriter(new FileWriter("log.txt", true))) {   // true = append
    w.write("started");
    w.newLine();
}
```

- `new FileWriter(name)` **creates** the file or **overwrites** it. Pass `true` as the second argument to append.
- If you forget to close (or flush) a buffered writer, the last block may never reach the disk.
  try-with-resources closes it for you.

## String methods you will use constantly

Strings are **immutable**. Every "change" returns a new String, and the original stays the same.

```java
String s = "  Juwan Limbo Al  ";
s.trim();                    // "Juwan Limbo Al"   (strip() also handles Unicode spaces)
s.trim().split(" ");         // ["Juwan", "Limbo", "Al"]
s.contains("Limbo");         // true
s.indexOf("Al");             // 14 (first index), -1 if absent
s.replace("Juwan", "Louis"); // new string with every "Juwan" replaced
s.toUpperCase();
s.substring(2, 7);           // "Juwan": from index 2 up to, not including, 7
"86".equals(token);          // compare content with equals(), never ==
Integer.parseInt("86");      // String to int; throws NumberFormatException on "8x"
String.join(", ", list);     // "a, b, c"
```

`split` takes a **regular expression** (next lesson). `"a  b".split(" ")` gives an empty string between
the two spaces. `split("\\s+")` splits on any run of whitespace.

## Building strings in a loop: StringBuilder

`result += piece` in a loop creates a new String every time. Use a `StringBuilder`:

```java
StringBuilder sb = new StringBuilder();
for (String name : names) sb.append(name).append('\n');
String text = sb.toString();
```

## The pattern behind the assessment tasks

The course's two tasks are both "load, search, maybe change, save":

1. Read the file into memory (`Files.readString` or `readAllLines`).
2. Split it into tokens (`split("\\s+")`).
3. Search with `equals` (exact token) or `contains` (substring). These differ: `"86"` is not a token of
   `"186"`, but `"186".contains("86")` is true.
4. To replace, build the new text and **write the whole file again**. Text files cannot be edited in place.

## Summary

- Reader/Writer are the bases. Wrap File versions in Buffered versions, and close with try-with-resources.
- `Files.readAllLines`, `readString` and `writeString` are the short modern API. Name the charset with the older classes.
- `FileWriter(name, true)` appends. Without `true`, it overwrites.
- Strings are immutable. Use `equals`, `split("\\s+")`, `replace`, and `StringBuilder` in loops.
