---
id: w01-06-swing-threads
title: "Swing GUIs and threads: frames, events, and keeping the window responsive"
week: 1
order: 6
minutes: 50
objectives:
  - build a small Swing window with components, a layout and an event listener
  - create threads with Runnable, and describe the thread lifecycle
  - explain the event dispatch thread (EDT) and why slow work must leave it
  - protect shared data with synchronized, and prefer an ExecutorService to raw threads
sources:
  - {id: nu-ccprgg2l, scope: "Week 10/SWINGNOTES.pdf: what Swing is, its packages, first JFrame program"}
  - {id: nu-ccprgg2l, scope: "Week 9/JAVASWINGNOTES2.pdf (scanned slides): Swing components and layouts"}
  - {id: nu-ccprgg2l, scope: "Week 10/JAVATHREADS1.pdf (scanned slides): what a thread is, lifecycle, creating threads, main thread, multithreading, thread pool"}
  - {id: nu-ccprgg2l, scope: "Week 10/sampleSwing/src/sampleswing/guiDormInfo.java (a form-style Swing program)"}
verified: false
---
# Swing GUIs and threads: frames, events, and keeping the window responsive

This lesson joins two course topics that meet in every real desktop program. **Swing** draws the window.
**Threads** let slow work run without freezing that window.

Swing (`javax.swing`) is Java's built-in GUI toolkit. It sits on top of the older AWT (`java.awt`).
Its components are drawn in Java itself ("lightweight"), so they look the same on every platform unless
you pick a native look and feel. New desktop projects often use JavaFX instead. Swing still ships with every
JDK, and its ideas carry over: components, layouts, events and one UI thread.

## A first window

```java
import javax.swing.*;
import java.awt.*;

public class Main {
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {               // build the UI on the event thread (see below)
            JFrame f = new JFrame("Counter");
            JLabel label = new JLabel("0");
            JButton button = new JButton("Add one");
            button.addActionListener(e -> label.setText(String.valueOf(Integer.parseInt(label.getText()) + 1)));

            f.setLayout(new FlowLayout());
            f.add(button);
            f.add(label);
            f.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);  // otherwise closing only hides the window
            f.pack();                                         // size to fit the components
            f.setVisible(true);
        });
    }
}
```

The core pieces:

| Piece | Examples |
|---|---|
| **Containers** hold components | `JFrame` (a window), `JPanel` (a group inside it), `JDialog` |
| **Components** | `JLabel`, `JButton`, `JTextField`, `JTextArea`, `JCheckBox`, `JComboBox`, `JTable` |
| **Layout managers** place them | `FlowLayout` (in a row), `BorderLayout` (N/S/E/W/center), `GridLayout` (equal cells), `BoxLayout` |
| **Listeners** react to events | `ActionListener` (button click, Enter in a text field), `MouseListener`, `KeyListener` |
| **Dialogs** | `JOptionPane.showMessageDialog(...)`, `showInputDialog(...)` |

A listener is an object with a method that Swing calls when the event happens. Since Java 8 you usually
write it as a lambda: `button.addActionListener(e -> ...)`.

## Threads: several things at once

A **thread** is one path of execution inside a program. Every program starts with the **main thread**.
Extra threads let work happen at the same time. On a multi-core CPU they can really run in parallel.

Create one by giving a `Thread` a `Runnable`, which is a task with a `run()` method:

```java
Runnable task = () -> {
    for (int i = 1; i <= 3; i++) System.out.println(Thread.currentThread().getName() + " " + i);
};
Thread t = new Thread(task, "worker");
t.start();          // start() creates the new thread, which then calls run(). Calling run() directly would not.
t.join();           // wait for it to finish (throws InterruptedException)
```

Implementing `Runnable` is preferred to `extends Thread`. Your class stays free to extend something else,
and the task is separate from the machinery that runs it.

**Lifecycle**: NEW (created) → RUNNABLE (after `start()`, running or ready to run) → BLOCKED / WAITING /
TIMED_WAITING (waiting for a lock, `join()`, or `sleep()`) → TERMINATED (after `run()` ends).

## Shared data needs protection

Two threads that update the same variable can lose updates. `count++` is really three steps: read, add, write.

```java
class Counter {
    private int count;
    synchronized void increment() { count++; }   // one thread at a time inside
    synchronized int get() { return count; }
}
```

`synchronized` lets only one thread at a time run the method on that object. The simpler choice is often
a ready-made thread-safe class: `AtomicInteger`, or `ConcurrentHashMap`.

## Thread pools: don't create threads by hand

Creating a thread per task is costly. An `ExecutorService` keeps a **pool** of threads and feeds tasks to them:

```java
try (ExecutorService pool = Executors.newFixedThreadPool(4)) {   // AutoCloseable since Java 19
    Future<Integer> f = pool.submit(() -> slowSum());
    System.out.println(f.get());                                  // waits for the result
}   // close() waits for submitted tasks, then shuts the pool down
```

Java 21 added **virtual threads**: `Executors.newVirtualThreadPerTaskExecutor()`. They are cheap enough to
run thousands of waiting tasks, such as network calls.

## The rule that joins both halves: the event dispatch thread

Swing is **not thread-safe**. All UI work runs on one thread, the **event dispatch thread (EDT)**.
Listeners run on it too. Two rules follow:

1. **Touch components only on the EDT.** Build the UI inside `SwingUtilities.invokeLater(...)`.
2. **Never do slow work on the EDT.** A 5-second loop inside a button listener freezes the whole window:
   no repaint and no clicks for 5 seconds.

Run the slow part in the background, then hand the result back to the EDT. `SwingWorker` does both:

```java
button.addActionListener(e -> {
    button.setEnabled(false);
    new SwingWorker<Long, Void>() {
        @Override protected Long doInBackground() { return slowSum(); }   // runs on a worker thread
        @Override protected void done() {                                 // runs on the EDT
            try { label.setText("Sum: " + get()); } catch (Exception ex) { label.setText("Failed"); }
            button.setEnabled(true);
        }
    }.execute();
});
```

## Summary

- Swing: containers hold components, layout managers place them, and listeners react to events. Set EXIT_ON_CLOSE.
- A thread is a separate path of execution. Use `Runnable` + `start()`, and `join()` to wait.
- Protect shared data with `synchronized` or atomic classes. Prefer an `ExecutorService` pool to raw threads.
- Swing has one UI thread (the EDT). Build the UI with `invokeLater`, and move slow work to a `SwingWorker`.
