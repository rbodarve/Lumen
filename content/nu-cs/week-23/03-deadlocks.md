---
id: w23-03-deadlocks
title: "Deadlocks: the four conditions, and how to prevent, avoid or recover"
week: 23
order: 3
minutes: 45
objectives:
  - state the four necessary conditions for deadlock
  - read a resource-allocation graph and find a cycle
  - compare prevention, avoidance, detection and recovery
  - run the Banker's safety algorithm and decide whether to grant a request
sources:
  - {id: nu-ccopsysl, scope: "Week 6/SNFN2.pdf (the three discussion questions: characterisation, methods for handling deadlocks, prevention / avoidance / detection / recovery)"}
  - {id: nu-ccopsysl, scope: "Week 4/Process Synchronization.pdf (deadlock avoidance as a synchronisation objective, from week 22)"}
verified: false
---
# Deadlocks: the four conditions, and how to prevent, avoid or recover

Week 22 ended with a bounded buffer that could deadlock if two semaphores were taken in the wrong order. This lesson treats deadlock in general. The Week 6 assignment asks three questions: what characterises a deadlock, what are the methods for handling it, and how do prevention, avoidance, detection and recovery work. This lesson answers all three.

## What a deadlock is

A set of processes is **deadlocked** when each one waits for something that only another process in the set can provide. None can move, so none ever will.

Classic picture: process A holds the printer and wants the scanner; process B holds the scanner and wants the printer.

## The four necessary conditions (Coffman, 1971)

A deadlock can occur only if **all four** hold at once:

1. **Mutual exclusion:** at least one resource can be used by only one process at a time.
2. **Hold and wait:** a process holds at least one resource while waiting for another.
3. **No preemption:** a resource is released only voluntarily by the process holding it.
4. **Circular wait:** there is a cycle P1 → P2 → … → Pn → P1, where each waits for a resource held by the next.

Break any one condition and deadlock becomes impossible.

## Resource-allocation graphs

Draw processes as circles and resources as boxes:

- an arrow **P → R** means P requests R;
- an arrow **R → P** means R is assigned to P.

```
  (A) ──request──> [Scanner]
   ^                   |
 assigned           assigned
   |                   v
[Printer] <──request── (B)
```

With one instance per resource, a **cycle means deadlock**. With several instances of a resource, a cycle means deadlock is *possible*, not certain.

## The four strategies

| strategy | idea | cost |
|---|---|---|
| prevention | design so that one condition can never hold | lower resource use; restrictive rules |
| avoidance | grant a request only if the system stays in a **safe state** | needs each process's maximum demand in advance |
| detection and recovery | let deadlocks happen, find them, then break them | detection cost; recovery hurts someone |
| ignore it | assume deadlocks are rare and reboot if needed | used by most desktop OSs for application resources |

**Prevention, one condition at a time:**

- Mutual exclusion: share what can be shared (read-only files). A printer cannot be shared, so this rarely helps.
- Hold and wait: request all resources at once, or release everything before asking again.
- No preemption: if a request fails, take back what the process holds.
- Circular wait: number all resource types and always request them in increasing order. A bank that always locks the lower account number first is applying this rule.

**Recovery options:** abort one or more processes in the cycle, or preempt resources from a victim and roll it back.

## Avoidance: the Banker's algorithm

A state is **safe** if there is some order in which every process can obtain its maximum demand and finish. A safe state cannot deadlock. An unsafe state *might*.

Example: 4 processes, 3 resource types (A, B, C), with available = (2, 1, 1).

| process | allocation | max | need = max − allocation |
|---|---|---|---|
| P0 | 1 0 1 | 3 2 2 | 2 2 1 |
| P1 | 2 1 0 | 2 2 1 | 0 1 1 |
| P2 | 0 1 1 | 1 2 3 | 1 1 2 |
| P3 | 1 0 0 | 4 1 1 | 3 1 1 |

**Safety check:**

1. Set work = available = (2, 1, 1).
2. Find an unfinished process whose need ≤ work. P1 fits: (0, 1, 1) ≤ (2, 1, 1).
3. Pretend it finishes: work += its allocation → (4, 2, 1).
4. Repeat. P0 fits (2, 2, 1) → work (5, 2, 2). P2 fits (1, 1, 2) → (5, 3, 3). P3 fits (3, 1, 1) → (6, 3, 3).

Every process can finish, in the order **P1, P0, P2, P3**, so the state is safe.

**Request check:** P2 asks for (1, 1, 0). The resources exist, since available is (2, 1, 1). But if granted, available drops to (1, 0, 1). P1 then needs one B and P0 needs two, and no process's need fits. The state would be **unsafe**, so the Banker's algorithm makes P2 wait.

By contrast, P0 asking for (1, 0, 0) leaves available at (1, 1, 1), and the order P1, P0, P2, P3 still works. That request is granted.

## Detection

Detection runs the same kind of check, with **current requests** in place of maximum needs. Any process that can never be marked finished is deadlocked. With one instance per resource type, it is simpler to look for a cycle in a **wait-for graph**: an arrow from each process to the process it waits for.

> **Takeaway:** deadlock needs all four Coffman conditions. Prevention breaks one, avoidance refuses unsafe states, and detection lets deadlocks happen and then breaks them.
