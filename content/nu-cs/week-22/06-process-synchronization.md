---
id: w22-06-process-synchronization
title: "Process synchronisation: race conditions, critical sections and semaphores"
week: 22
order: 6
minutes: 45
objectives:
  - explain a race condition with a lost-update interleaving
  - state the requirements of a solution to the critical-section problem
  - compare mutexes, semaphores, condition variables, monitors and spinlocks
  - describe the bounded-buffer and readers–writers problems and their synchronisation rules
sources:
  - {id: nu-ccopsysl, scope: "Week 4/Process Synchronization.pdf (objectives, mechanisms, critical sections, cooperative and independent synchronisation, bounded buffer, readers–writers, solutions for the critical section)"}
verified: false
---
# Process synchronisation: race conditions, critical sections and semaphores

Lesson 5 shared the CPU between processes. This lesson shares **data** between them. When two processes or threads touch the same data at the same time, the result can depend on the exact timing. That timing bug is a **race condition**.

## A lost update

Two threads, A and B, each add 1 to a shared counter that starts at 0. In machine terms, `counter += 1` is three steps: read the value, add 1, write it back.

Run them one after the other and the counter ends at 2. Now interleave them:

| step | A | B | counter |
|---|---|---|---|
| 1 | read 0 | | 0 |
| 2 | | read 0 | 0 |
| 3 | add → 1 | | 0 |
| 4 | | add → 1 | 0 |
| 5 | write 1 | | 1 |
| 6 | | write 1 | **1** |

One increment vanished. I enumerated all 20 ways to interleave the two three-step sequences: **only 2 give the correct answer**, the two where one thread finishes before the other starts. The other 18 lose an update.

Races are hard to find because the bad interleavings are rare in practice, so a program can pass its tests and still fail later.

## The critical-section problem

A **critical section** is code that touches shared data. The slides' first objective is **mutual exclusion**: at most one process inside at a time. A complete solution must satisfy three requirements (the standard textbook list):

1. **Mutual exclusion:** no two processes are in the critical section at once.
2. **Progress:** if nobody is inside, a process that wants to enter can, without waiting on processes that are not interested.
3. **Bounded waiting:** each process gets in after a bounded number of turns by others, so nobody starves.

The slides add the wider goals: avoid deadlock, keep execution orderly, and share resources fairly.

## The tools

| tool | what it is | typical use |
|---|---|---|
| mutex (lock) | a lock with two states; only the holder may release it | protect one critical section |
| semaphore | an integer counter with `wait` (decrement, block at 0) and `signal` (increment, wake a waiter) | count free slots, or signal events |
| condition variable | a queue of threads waiting for a condition; used with a mutex | "wait until the buffer is not empty" |
| monitor | an object whose methods run under one built-in lock, plus condition variables | structured, safer concurrency (Java `synchronized`) |
| spinlock | a lock that busy-waits in a loop | very short waits inside the kernel, on multicore machines |

A semaphore that starts at 1 behaves like a lock (a *binary* semaphore). One that starts at n lets n processes in at once (a *counting* semaphore).

In Python, a lock fixes the lost update:

```python
import threading

counter = 0
lock = threading.Lock()

def work():
    global counter
    for _ in range(100_000):
        with lock:          # critical section
            counter += 1

threads = [threading.Thread(target=work) for _ in range(2)]
for t in threads: t.start()
for t in threads: t.join()
print(counter)              # always 200000 with the lock
```

Without the `with lock:` line, a run *can* print less than 200 000. Whether it does on your machine depends on the interpreter version and on timing. That unpredictability is the point.

## "Cooperative" and "independent" synchronisation

The slides split synchronisation into **cooperative** (non-preemptive: processes agree to coordinate themselves) and **independent** (preemptive: the kernel enforces it). Be careful with these words. Most textbooks use "independent" and "cooperating" to describe **processes**, not synchronisation:

- an **independent process** shares no data with others and needs no synchronisation;
- **cooperating processes** share data, and they are exactly the ones that need it.

Learn the slides' terms for the course, and the textbook terms for everything else.

## Classic problem 1: the bounded buffer

Producers add items to a fixed-size buffer, and consumers remove them. Producers must block when the buffer is full, and consumers when it is empty. The standard solution uses three semaphores:

```
empty = Semaphore(N)   # free slots
full  = Semaphore(0)   # filled slots
mutex = Semaphore(1)   # protects the buffer itself

producer:  wait(empty); wait(mutex); add item;    signal(mutex); signal(full)
consumer:  wait(full);  wait(mutex); remove item; signal(mutex); signal(empty)
```

The order matters. If a producer took `mutex` before `empty` and found the buffer full, it would sleep holding the lock. No consumer could then enter to free a slot: a **deadlock**.

## Classic problem 2: readers and writers

Many readers may read shared data at the same time, because reading changes nothing. A writer needs the data alone: no other writer and no reader. The simple solution lets readers in while any reader is inside. A steady stream of readers can then **starve** the writers, which is why variants exist that give writers priority.

> **Takeaway:** whenever two flows of control share data, decide who may touch it when, and prove the order cannot deadlock.
