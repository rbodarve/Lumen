---
id: w23-01-round-robin
title: "CPU scheduling, part 2: Round Robin and the time quantum"
week: 23
order: 1
minutes: 40
objectives:
  - simulate Round Robin with arrival times and a time quantum
  - compute completion, turnaround, waiting and response times from a Gantt chart
  - explain how the quantum trades waiting time against response time and context switches
  - spot the ready-queue rule that changes Round Robin results
sources:
  - {id: nu-ccopsysl, scope: "Week 6/Round Robin Algorithm.pdf (definition, five-process example with quantum 4, steps, average waiting time, characteristics, disadvantages)"}
  - {id: nu-ccopsysl, scope: "Week 3/CPU-SCHED-FCFS-NOTES.pdf (criteria and formulas, from week 22)"}
verified: false
---
# CPU scheduling, part 2: Round Robin and the time quantum

FCFS (week 22) lets one long job hold the CPU. **Round Robin** (RR) fixes that with a timer. Each process runs for at most one **time quantum**, then goes to the back of the ready queue. RR is preemptive and is the basis of time-sharing systems.

## The rule

1. Keep a FIFO ready queue.
2. Give the CPU to the process at the front for up to q time units.
3. If it finishes within the quantum, it leaves. Otherwise it is preempted and rejoins the queue at the back.

One detail decides many exam answers. When a process is preempted at the same moment that new processes arrive, which goes first? The usual convention, and the one the slides follow, is: **new arrivals join the queue before the preempted process**.

## The slides' example (q = 4)

| process | arrival | burst |
|---|---|---|
| P1 | 0 | 5 |
| P2 | 1 | 6 |
| P3 | 2 | 3 |
| P4 | 3 | 1 |
| P5 | 4 | 5 |

```
| P1  | P2  | P3 |P4| P5  |P1| P2 |P5|
0     4     8    11 12    16 17   19 20
```

How it unfolds:

- t = 0: only P1 is ready. It runs 4 units, and 1 unit remains.
- t = 4: P2–P5 have arrived, so they queue first, then P1. The queue is P2, P3, P4, P5, P1.
- P2 runs 4 (2 left). P3 finishes at 11. P4 finishes at 12. P5 runs 4 (1 left).
- P1 finishes at 17, P2 at 19, P5 at 20.

| process | completion | TAT | WT | response |
|---|---|---|---|---|
| P1 | 17 | 17 | 12 | 0 |
| P2 | 19 | 18 | 12 | 3 |
| P3 | 11 | 9 | 6 | 6 |
| P4 | 12 | 9 | 8 | 8 |
| P5 | 20 | 16 | 11 | 8 |
| average | | 13.8 | **9.8** | 5.0 |

This matches the slides' average waiting time of 9.8. One slip in the slides: step 6 says "P5 is completed, so it will again be added to the ready queue". P5 is **not** completed at that point (1 unit is left); that is why it rejoins the queue.

**Response time** is the time from arrival to the first moment on the CPU. RR is designed to keep it low.

## Choosing the quantum

I ran the same five processes with different quanta:

| quantum | context switches | average WT | average TAT |
|---|---|---|---|
| 1 | 19 | 8.6 | 12.6 |
| 2 | 11 | 9.4 | 13.4 |
| 3 | 7 | 7.8 | 11.8 |
| 4 | 7 | 9.8 | 13.8 |
| 5 | 5 | 8.2 | 12.2 |
| 6 or more | 4 | 7.0 | 11.0 |

The patterns:

- **No smooth trend in the averages:** waiting time goes 8.6, 9.4, 7.8, 9.8, 8.2, 7.0 as q grows. It depends on exactly which bursts a
  quantum cuts, so try several values instead of assuming that a bigger or smaller q is always better.

- **Large q:** once q is at least the longest burst, RR becomes FCFS. Here FCFS has the lowest average waiting time, but in general a long job at the front can block everyone again.
- **Small q:** response time improves, but the number of switches grows fast. Each switch costs real time (saving and loading registers, cache effects), and the table above counts that cost as zero.
- **Rule of thumb** from textbooks: choose q so that most CPU bursts (often about 80%) finish within one quantum. The slides state the same trade-off.

## Characteristics

- **Fair:** each ready process gets the CPU within (n − 1) × q time units, where n is the number of processes in the queue.
- **No starvation:** every process eventually reaches the front.
- **Averages:** waiting and turnaround times are often worse than SJF's (lesson 2), because short jobs also take turns.

The slides also call RR "the oldest" scheduling algorithm. FCFS is older and simpler; RR is better described as the classic time-sharing algorithm.

> **Takeaway:** Round Robin buys responsiveness with preemption. The quantum sets the price.
