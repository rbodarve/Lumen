---
id: w02-03-hardware-cpu
title: "Computer hardware and the CPU: cores, threads, clock speed and cache"
week: 2
order: 3
minutes: 40
objectives:
  - separate hardware from software, and peripherals from internal components
  - explain what the CPU does in one fetch-decode-execute cycle
  - compute logical cores from cores and threads per core, and say when more cores help
  - explain why clock speeds only compare within one CPU family, and why caches exist
sources:
  - {id: nu-cthasopl, scope: "Week 3/1. Computer Hardware.pdf: hardware vs software, external (peripheral) and internal components"}
  - {id: nu-cthasopl, scope: "Week 4/2. Central Processing Unit.pdf: CPU, cores, threads, clock speed, base/boost frequency, cache L1-L3, picking a CPU"}
verified: false
---
# Computer hardware and the CPU: cores, threads, clock speed and cache

You have written programs for a term. This subject looks at the machine that runs them. Knowing the
hardware explains things you have already seen. Last week 4 threads lost updates because cores really run
at the same time. A program slows down when its data no longer fits in cache.

## Hardware, software, and two kinds of components

**Hardware** is every physical part. **Software** is the instructions that tell the hardware what to do.
Neither is useful alone.

| External (peripherals) | Internal |
|---|---|
| **Input**: keyboard, mouse, touchpad, microphone, camera, scanner | **Motherboard**: the board everything connects to |
| **Output**: monitor, printer, speakers, headphones | **CPU**: runs instructions |
| **Storage**: USB flash drive, external disk | **RAM**: fast, temporary working memory |
| | **Storage**: HDD or SSD; optical drive in older PCs |
| | **PSU**: power supply; **GPU**: graphics; **NIC**: network |

## What the CPU actually does

The **central processing unit** executes machine instructions. Each one is a simple arithmetic, logic,
memory or control step. It repeats one loop billions of times per second:

```
 ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
 │  FETCH   │──► │  DECODE  │──► │ EXECUTE  │──► │ WRITE    │──┐
 │ next     │    │ what op? │    │ ALU does │    │ BACK     │  │
 │ instr.   │    │ operands?│    │ the work │    │ result   │  │
 └──────────┘    └──────────┘    └──────────┘    └──────────┘  │
      ▲─────────────────────────────────────────────────────────┘
```

Inside: the **control unit** steers the loop. The **ALU** (arithmetic logic unit) computes. **Registers**
are a few tiny, very fast storage slots. **Caches** come next.

## Cores and threads

A **core** is a complete processing unit. A 4-core CPU runs 4 instruction streams at once. Before multi-core
chips, boards had several CPU sockets, which was expensive.

**Simultaneous multithreading** (Intel calls it Hyper-Threading) lets one core keep two instruction
streams ready. While one waits, for example for memory, the core works on the other. The operating system
sees each stream as a **logical core**:

$$\text{logical cores} = \text{physical cores} \times \text{threads per core}$$

4 cores × 2 threads = 8 logical cores. A second thread on the same core is **not** a second core. It fills
idle moments, typically worth well under 2× the speed.

**More cores help only if the program uses them.** A single-threaded program uses one core however many
exist. Video encoding, compiling and ML training split well across cores. Many games and simple scripts do not.
This is the hardware side of last week's thread lesson.

## Clock speed

The **clock** ticks at a fixed rate. 3.2 GHz means 3.2 billion cycles per second. Two cautions:

- **Instructions per cycle differ.** One design finishes several instructions per cycle, another takes
  several cycles for one. Compare clock speeds only **within one brand and generation**. Across families,
  compare benchmarks.
- **Base vs boost.** The base frequency is the sustained speed. Boost (Turbo) is the maximum, reached for
  short bursts when temperature and power allow.

Higher clocks cost power and heat. Power grows faster than linearly with frequency, because higher clocks
also need higher voltage. That is why chip makers moved to more cores instead of ever-higher clocks.

## Cache: memory inside the CPU

Main memory (DRAM) takes about 80-100 ns to answer. At 3-4 GHz that is several hundred cycles. A CPU that waited on every access would idle
most of the time. **Caches** are small, fast SRAM memories on the chip that keep recently used data:

| Level | Typical size | Speed | Shared? |
|---|---|---|---|
| L1 | tens of KB per core | fastest (a few cycles) | per core |
| L2 | ~1 MB per core | slower | usually per core |
| L3 | several to tens of MB | slower still, still far faster than RAM | shared by all cores |

SRAM is roughly 10-100× faster than DRAM, but much more expensive per bit. So caches stay small. They work
because programs reuse data (**temporal locality**) and use neighbouring data (**spatial locality**).
Walking an array in order is cache-friendly. Jumping randomly through a big array is not.

## Picking a CPU

1. Start from the **workload**: office work, gaming, compiling, ML training.
2. Choose **cores/threads** for parallel work, and **single-core speed** for lightly threaded work.
3. Compare **benchmarks and reviews**, not just GHz.
4. Check **compatibility**: the socket and chipset must match the motherboard (next lesson).

## Summary

- Peripherals do input/output from outside. Internal parts (board, CPU, RAM, storage, PSU) process and store.
- The CPU loops fetch → decode → execute → write back.
- Logical cores = cores × threads per core. More cores help only parallel programs.
- Compare GHz only within one CPU family. Caches (L1 < L2 < L3) hide slow RAM by exploiting locality.
