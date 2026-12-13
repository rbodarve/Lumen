---
id: w23-05-virtual-memory-page-replacement
title: "Virtual memory: demand paging and page replacement"
week: 23
order: 5
minutes: 45
objectives:
  - explain demand paging, page faults and thrashing
  - simulate FIFO, LRU and optimal page replacement and count page faults
  - check a worked replacement table step by step
  - describe Belady's anomaly and why LRU does not suffer from it
sources:
  - {id: nu-ccopsysl, scope: "Week 11/Operating Systems.pdf (virtual memory, demand paging, FIFO / LRU / optimal tables on the reference string 7 0 1 2 0 3 0 4 2 3 with 3 frames, thrashing)"}
  - {id: nu-ccopsysl, scope: "Week 3/OSLEC-PART1.pdf (virtual memory and paging, from week 22)"}
verified: false
---
# Virtual memory: demand paging and page replacement

Week 22 introduced paging: logical pages map to physical frames. **Virtual memory** goes one step further. A process does not need all its pages in RAM, only the ones it is using. The rest stay on disk.

## Demand paging and page faults

With **demand paging**, a page is loaded only when the process first touches it.

1. The process accesses a page. The page table says "not in memory".
2. The hardware raises a **page fault**, a trap into the OS.
3. The OS finds a free frame. If none is free, it picks a **victim** page to evict (writing it to disk first if it was modified).
4. The OS reads the needed page from disk, updates the page table and restarts the instruction.

A read takes about 100,000 times longer from a hard disk than from memory, and about 1,000 times longer from an SSD. So the number of page faults dominates performance, and the choice of victim matters.

## Three replacement policies

The Week 11 slides use the reference string **7 0 1 2 0 3 0 4 2 3** with 3 frames. "F" marks a fault; the frames are shown after each step.

| ref | 7 | 0 | 1 | 2 | 0 | 3 | 0 | 4 | 2 | 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| **FIFO** | 7 F | 7 0 F | 7 0 1 F | 2 0 1 F | 2 0 1 | 2 3 1 F | 2 3 0 F | 4 3 0 F | 4 2 0 F | 4 2 3 F |
| **LRU** | 7 F | 7 0 F | 7 0 1 F | 2 0 1 F | 2 0 1 | 2 0 3 F | 2 0 3 | 4 0 3 F | 4 0 2 F | 4 3 2 F |
| **Optimal** | 7 F | 7 0 F | 7 0 1 F | 2 0 1 F | 2 0 1 | 2 0 3 F | 2 0 3 | 2 4 3 F | 2 4 3 | 2 4 3 |

| policy | evicts | faults | final frames |
|---|---|---|---|
| FIFO | the page loaded longest ago | 9 | {2, 3, 4} |
| LRU | the page **used** longest ago | 8 | {2, 3, 4} |
| optimal | the page used furthest in the future | 6 | {2, 3, 4} |

**Optimal** (also called OPT or MIN) cannot be built, because it needs the future. It serves as the yardstick: no policy can have fewer faults. **LRU** approximates it by assuming the recent past predicts the near future, which is the idea of locality.

## Checking the slides' LRU table

The slides give the LRU final state as [0, 2, 3]. The error starts at step 6, the reference to page 3:

- Frames are {0, 1, 2}. Page 0 was used at step 5 (just now), page 2 at step 4, and page 1 at step 3.
- LRU must evict **page 1**, the one used longest ago.
- The slides evict page **0** instead, the page used most recently. From that point their table follows a different path.

The slides' FIFO table is correct. Their optimal table ends in the right final state, {2, 3, 4}, but it also slips at step 8: it evicts page 2, which is needed at the very next step, instead of page 0, which is never used again. That costs it extra faults. Step-by-step checks like these are exactly what the exercise below automates.

## Belady's anomaly

Surely more frames always means fewer faults? Not for FIFO. On the reference string 1 2 3 4 1 2 5 1 2 3 4 5:

| policy | 3 frames | 4 frames |
|---|---|---|
| FIFO | 9 faults | **10 faults** |
| LRU | 10 faults | 8 faults |

FIFO got worse with more memory. This is **Belady's anomaly**. LRU and optimal are **stack algorithms**: the pages held with n frames are always a subset of those held with n + 1 frames. Such algorithms can never show the anomaly.

## Thrashing

If processes do not have enough frames for the pages they use actively (their **working set**), they fault constantly. The CPU then waits on the disk, so utilisation drops. A naive scheduler sees idle CPU and admits more processes, which makes it worse. This collapse is **thrashing**. Remedies:

- give each process enough frames for its working set;
- reduce the number of processes in memory (suspend some);
- watch the page-fault frequency and adjust frames per process.

> **Takeaway:** count faults, not hits. Optimal sets the floor, LRU usually comes close, and FIFO can get worse with more memory.
