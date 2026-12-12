---
id: w02-05-memory-storage
title: "Memory and storage: RAM specs, latency, bandwidth, HDD and SSD"
week: 2
order: 5
minutes: 45
objectives:
  - tell volatile from non-volatile, and primary from secondary memory
  - read a RAM label (type, speed, CAS timings, voltage, capacity)
  - compute true latency in nanoseconds and peak bandwidth in GB/s
  - explain dual channel, and compare HDD, SATA SSD and NVMe SSD
sources:
  - {id: nu-cthasopl, scope: "Week 8/4. Computer Memory.pdf: volatile/non-volatile, primary/secondary, RAM specifications, DDR generations table, frequency, latency and timings, true latency, bandwidth, channels, storage devices"}
verified: false
---
# Memory and storage: RAM specs, latency, bandwidth, HDD and SSD

Every bit a computer uses lives in a memory cell that holds 0 or 1. Memory types trade **speed**,
**capacity**, **cost** and **persistence** against each other. That trade-off explains the whole hierarchy.

## Two ways to sort memory

| | Volatile (lost when power is off) | Non-volatile (kept without power) |
|---|---|---|
| **Primary** (CPU works on it directly) | registers, cache (SRAM), RAM (DRAM) | firmware ROM/flash |
| **Secondary** (long-term storage) | none | HDD, SSD, USB flash, optical disc |

The hierarchy, fastest and smallest first:

```
 registers → L1/L2/L3 cache → RAM → SSD → HDD
 ~1 ns        1-40 ns         ~80-100 ns   ~0.1 ms (NVMe) .. ~10 ms (HDD seek)
 bytes        KB..MB          GB           TB             TB
```

Each step down is roughly 10× to 1000× slower and much cheaper per byte.

## Reading a RAM label

A module sold as **DDR4-3000 CL16-18-18-38 1.35V 8GB** says:

| Field | Meaning |
|---|---|
| **DDR4** | generation; boards take one generation only |
| **3000** | data rate in **MT/s** (mega-transfers per second). Often sold as "MHz", but the real clock is half |
| **CL16-18-18-38** | timings in clock cycles: CAS latency, tRCD, tRP, tRAS |
| **1.35V** | operating voltage |
| **8GB** | capacity of this module |

**DDR** (double data rate) moves data on both the rising and falling edge of the clock. That is why the
transfer rate is twice the clock. Each generation raises speed and lowers voltage:

| Generation | Year | Data rate (MT/s) | Voltage |
|---|---|---|---|
| DDR3 | 2007 | 1066-1600 (later higher) | 1.5 V (1.35 V low-voltage) |
| DDR4 | 2014 | 2133-3200 (more with overclocking) | 1.2 V |
| DDR5 | 2020-21 | 3200-6400+ | 1.1 V |

## Latency: cycles are not nanoseconds

**CAS latency (CL)** is how many clock cycles the module takes to start sending requested data. A higher
CL on faster RAM can still mean **less** waiting. Convert to time:

$$\text{true latency (ns)} = \frac{\text{CL} \times 2000}{\text{data rate (MT/s)}}$$

The 2000 comes from two facts: the clock is half the data rate, and 1 µs = 1000 ns.

- DDR3-1600 CL11: 11 × 2000 / 1600 = **13.75 ns**
- DDR4-2400 CL13: 13 × 2000 / 2400 ≈ **10.83 ns**
- DDR4-3000 CL16: 16 × 2000 / 3000 ≈ **10.67 ns**

The other three timings (tRCD, tRP, tRAS) cover opening and closing memory rows. Lower is faster.

## Bandwidth and channels

**Bandwidth** is how many bytes per second can move. Each DDR channel is 64 bits (8 bytes) wide:

$$\text{peak bandwidth (GB/s)} = \frac{\text{MT/s} \times 8 \times \text{channels}}{1000}$$

DDR4-3200 on one channel gives 25.6 GB/s. **Dual channel** (two modules in the right paired slots) doubles
it to 51.2 GB/s. So 2 × 8 GB usually beats 1 × 16 GB, even though the capacity is the same. Integrated
graphics, which use system RAM, gain the most.

Latency is how long until the **first** byte arrives. Bandwidth is how fast the **rest** flows. A highway
analogy: latency is the drive time, bandwidth is the number of lanes.

## Storage

| Device | How it works | Typical sequential speed | Notes |
|---|---|---|---|
| **HDD** | spinning magnetic platters + moving head | 100-250 MB/s | cheapest per TB; slow random access (seek ~10 ms) |
| **SATA SSD** | flash memory over the SATA bus | ~550 MB/s (SATA limit) | no moving parts; huge gain in random access |
| **NVMe SSD (M.2)** | flash over PCIe lanes | 3,000-7,000+ MB/s | fastest; plugs into an M.2 slot |

For everyday responsiveness (boot, opening apps), **random** access speed matters most. That is why any SSD
feels far faster than an HDD.

A small calculation, in Python, the language of the later ML subjects:

```python
def true_latency_ns(cl: int, mts: int) -> float:
    return cl * 2000 / mts

print(round(true_latency_ns(16, 3000), 2))   # 10.67
```

## Summary

- Volatile memory (cache, RAM) loses data without power. Non-volatile memory (SSD, HDD) keeps it. Primary = what the CPU works on directly.
- A RAM label gives the generation, data rate (MT/s), timings (CL first), voltage and capacity.
- True latency = CL × 2000 / MT/s. Bandwidth = MT/s × 8 bytes × channels. Dual channel doubles bandwidth.
- HDD < SATA SSD < NVMe SSD in speed. SSDs win most on random access.
