---
id: w23-02-sjf-srtf-priority
title: "CPU scheduling, part 3: SJF, SRTF and priority scheduling"
week: 23
order: 2
minutes: 40
objectives:
  - schedule a process set with non-preemptive SJF and with preemptive SJF (SRTF)
  - explain why SJF minimises average waiting time and why it can starve long jobs
  - estimate the next CPU burst with exponential averaging
  - schedule by priority and explain aging
sources:
  - {id: nu-ccopsysl, scope: "Week 6/SJF-AC2.pdf (Activity 2 process table, solution, Java program instructions)"}
  - {id: nu-ccopsysl, scope: "Week 3/OSLEC-PART1.pdf (Shortest Job Next and Priority scheduling, starvation)"}
verified: false
---
# CPU scheduling, part 3: SJF, SRTF and priority scheduling

FCFS ignores job length, and Round Robin spreads time evenly. **Shortest Job First** (SJF) uses the job length: whenever the CPU is free, it runs the ready process with the smallest burst.

## Activity 2: non-preemptive SJF

| process | arrival | burst |
|---|---|---|
| P1 | 3 | 1 |
| P2 | 1 | 4 |
| P3 | 4 | 2 |
| P4 | 0 | 6 |
| P5 | 2 | 3 |

At t = 0 only P4 is ready, so it runs to completion. At t = 6 everyone is waiting, so they run shortest first.

```
| P4          |P1| P3 | P5   | P2      |
0             6  7    9      12        16
```

| process | exit | TAT | WT |
|---|---|---|---|
| P1 | 7 | 4 | 3 |
| P2 | 16 | 15 | 11 |
| P3 | 9 | 5 | 3 |
| P4 | 6 | 6 | 0 |
| P5 | 12 | 10 | 7 |
| average | | **8** | **4.8** |

These match the activity's solution.

Two slips in the activity handout:

- Its introduction is copied from the FCFS handout: "tasks are executed in the order they arrive, without any prioritization". SJF does the opposite.
- The worked solution is non-preemptive, but instruction 3 asks for "SJF pre-emptive". These are different algorithms with different answers.

## Preemptive SJF: SRTF

**Shortest Remaining Time First** (SRTF) re-decides whenever a process arrives. If the newcomer's burst is shorter than the **remaining** time of the running process, it takes the CPU. Ties go to the earlier arrival.

```
|P4|P2   |P1|P2   | P3   | P5     | P4             |
0  1     3  4     6      8        11               16
```

- t = 1: P2 (4) beats P4's remaining 5.
- t = 2: P5 (3) ties P2's remaining 3; P2 arrived first and keeps the CPU.
- t = 3: P1 (1) preempts P2.
- t = 4: P3 (2) ties P2's remaining 2; P2 continues and finishes at 6.

| process | TAT | WT |
|---|---|---|
| P1 | 1 | 0 |
| P2 | 5 | 1 |
| P3 | 4 | 2 |
| P4 | 16 | 10 |
| P5 | 9 | 6 |
| average | **7** | **3.8** |

SRTF lowers the average wait from 4.8 to 3.8. The price is paid by P4, the longest job: its wait rises from 0 to 10.

## Why SJF is optimal, and why it is risky

**Optimal:** when all jobs are ready together, running shorter jobs first minimises average waiting time. Moving a short job ahead of a long one reduces the short job's wait by more than it increases the long job's wait. SRTF is the preemptive version of this guarantee.

**Risky:**

1. **Starvation:** if short jobs keep arriving, a long job may never run.
2. **Unknown bursts:** the OS cannot know the next burst in advance. It predicts it from past bursts by **exponential averaging**:

```
τ(next) = α · t(last actual burst) + (1 − α) · τ(previous guess)
```

With α = 0.5, a first guess of 10 and actual bursts 6, 4, 6, 4, 13, 13, 13, the guesses are 10, 8, 6, 6, 5, 9, 11, 12. The guess follows the process's recent behaviour.

## Priority scheduling

Each process gets a priority number; the CPU goes to the highest priority. Here a **lower number means higher priority**, a common convention. Always check which convention a problem uses.

| process | arrival | burst | priority |
|---|---|---|---|
| P1 | 0 | 4 | 3 |
| P2 | 1 | 3 | 1 |
| P3 | 2 | 1 | 4 |
| P4 | 3 | 5 | 2 |

Non-preemptive: P1 runs 0–4. Then P2 (priority 1) runs 4–7, P4 (2) runs 7–12 and P3 (4) runs 12–13. The waits are 0, 3, 10 and 4, an average of 4.25.

P3 has the shortest burst but waits longest, because its priority is lowest. SJF is the special case of priority scheduling where priority = predicted burst length.

**Aging** prevents starvation: raise a process's priority gradually while it waits. Eventually any process becomes the highest priority.

## The lab program

The activity asks for a Java program for 3–5 processes that prints exit, turnaround and waiting times with their averages, and asks "Try again?". The core is the loop from the exercises below: track the clock, pick the shortest ready process, and jump the clock forward when nothing is ready.

> **Takeaway:** SJF gives the best average wait when burst lengths are known. Real systems predict the bursts and use aging to protect long jobs.
