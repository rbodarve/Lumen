---
id: w22-05-fcfs-scheduling
title: "CPU scheduling, part 1: criteria, formulas and first come, first served"
week: 22
order: 5
minutes: 40
objectives:
  - describe the CPU–I/O burst cycle and the difference between preemptive and non-preemptive scheduling
  - define the scheduling criteria and compute turnaround and waiting times
  - simulate FCFS with arrival times, including idle gaps
  - explain the convoy effect with numbers
sources:
  - {id: nu-ccopsysl, scope: "Week 3/CPU-SCHED-FCFS-NOTES.pdf (objectives, burst cycle, preemptive vs non-preemptive, criteria, FCFS, example 2)"}
  - {id: nu-ccopsysl, scope: "Week 3/LAB-ACT-FCFS.pdf (four-process lab table, Java lab activity)"}
  - {id: nu-ccopsysl, scope: "Week 3/OSLEC-PART1.pdf (list of scheduling algorithms)"}
verified: false
---
# CPU scheduling, part 1: criteria, formulas and first come, first served

When several processes are ready, the CPU can run only one at a time on each core. The **scheduler** picks which one. This lesson sets up the vocabulary and analyses the simplest policy, first come, first served (FCFS).

## The burst cycle

A process alternates between **CPU bursts** (computing) and **I/O bursts** (waiting for disk, network or the user). It starts with a CPU burst and ends with one.

- An **I/O-bound** process has many short CPU bursts (an editor, a web server).
- A **CPU-bound** process has a few long ones (training a model, video encoding).

A good scheduler keeps both kinds moving.

## Preemptive or not

- **Non-preemptive:** once a process has the CPU, it keeps it until it finishes its burst or starts I/O. Simple, with little overhead, but one long burst blocks everyone.
- **Preemptive:** the OS can take the CPU away (for example, when a time slice runs out) and put the process back in the ready queue. Flexible, but each switch costs time.

FCFS is non-preemptive.

## Criteria and formulas

| criterion | meaning | goal |
|---|---|---|
| CPU utilisation | share of time the CPU is busy | high |
| throughput | processes completed per unit time | high |
| turnaround time | completion − arrival | low |
| waiting time | time spent in the ready queue = turnaround − burst | low |
| response time | arrival → first time on the CPU | low |

```
turnaround (TAT) = completion time − arrival time
waiting time (WT) = turnaround time − burst time
throughput = number of processes / total time
```

The notes also contain the line "Burst Time = Execution time + waiting time". That describes **turnaround**, not burst: burst time is only the CPU time a process needs.

## FCFS

Processes run in arrival order, from a FIFO queue. Ties go to the smaller process ID. A process starts at its arrival time or when the CPU becomes free, whichever is later.

### The notes' example: the convoy effect

Three processes arrive at time 0 in the order P1 (burst 24), P2 (3), P3 (3).

```
| P1                      | P2 | P3 |
0                         24   27   30
```

| process | completion | TAT | WT |
|---|---|---|---|
| P1 | 24 | 24 | 0 |
| P2 | 27 | 27 | 24 |
| P3 | 30 | 30 | 27 |
| average | | 27 | 17 |

Throughput is 3 processes in 30 ms, 0.1 per ms. (The notes write "3 jobs/30 sec" even though the times are in ms.)

Now let the short jobs arrive first: P2, P3, P1.

```
| P2 | P3 | P1                      |
0    3    6                         30
```

Average waiting drops from 17 to **3**, and average turnaround from 27 to **13**. The total work and the finishing time (30) are unchanged. Only the order changed. Short jobs stuck behind a long one is the **convoy effect**.

### The lab table: different arrival times

| process | arrival | burst |
|---|---|---|
| P1 | 0 | 8 |
| P2 | 1 | 4 |
| P3 | 2 | 9 |
| P4 | 3 | 5 |

```
| P1      | P2   | P3        | P4    |
0         8      12          21      26
```

| process | completion | TAT = C − A | WT = TAT − B |
|---|---|---|---|
| P1 | 8 | 8 | 0 |
| P2 | 12 | 11 | 7 |
| P3 | 21 | 19 | 10 |
| P4 | 26 | 23 | 18 |
| total / average | | 61 / 15.25 | 35 / 8.75 |

Throughput: 4 processes in 26 ms, about 0.154 per ms.

### Idle gaps

If the queue is empty, the CPU waits. P1 (arrival 0, burst 3), P2 (5, 2), P3 (6, 4):

```
| P1 | idle | P2 | P3   |
0    3      5    7      11
```

P2 waits 0, P3 waits 1. A simulator must use `start = max(clock, arrival)`, or it will invent negative waits.

## A preview of what comes next

The lecture also lists Shortest Job Next (SJN, also called SJF), Round Robin, Priority and multilevel feedback queues. On the lab table, non-preemptive SJF runs P4 (burst 5) before P3 (burst 9) and cuts the average wait from 8.75 to **7.75**. Week 23 covers these algorithms properly.

## The lab activity

The lab asks for a Java program that reads the processes, prints the table and computes the total and average waiting and turnaround times. The exercises below build the same logic in Python. The Java version is a direct translation: an array of processes sorted by arrival, one loop that tracks the clock.

> **Takeaway:** FCFS is fair in order and never starves anyone, but its averages depend heavily on who arrives first.
