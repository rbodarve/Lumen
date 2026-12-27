---
id: w22-04-operating-systems-overview
title: "Operating systems: what they do, how they are built, and how memory is managed"
week: 22
order: 4
minutes: 40
objectives:
  - place the operating system in the layers of a computer system
  - list the main jobs of an OS and its main components
  - distinguish the common types of operating systems with examples
  - translate a logical address to a physical one with a page table, and allocate memory with first fit
sources:
  - {id: nu-ccopsysl, scope: "Week 3/CCOPSYSLCOM221-SCO.pdf (course outcomes and topics)"}
  - {id: nu-ccopsysl, scope: "Week 3/OSLEC-P1-OVERVIEW.pdf (definition, structure of a computer system, history, types, architecture and components)"}
  - {id: nu-ccopsysl, scope: "Week 3/OSLEC-PART1.pdf (process scheduling, memory management, storage management)"}
verified: false
---
# Operating systems: what they do, how they are built, and how memory is managed

This lesson starts the Operating Systems course. The syllabus promises two skills: explaining how an OS manages processes, memory and files, and analysing CPU scheduling algorithms. This lesson gives the map; lesson 5 starts the scheduling analysis.

## Where the OS sits

An operating system is the program that manages the hardware and provides services to other programs. The lecture describes a computer system in five layers:

```
+---------------------------------------------+
| Users                                       |
+---------------------------------------------+
| Application programs  (browsers, games, IDE)|
+---------------------------------------------+
| System programs       (shells, editors)     |
+---------------------------------------------+
| Operating system      (kernel + services)   |
+---------------------------------------------+
| Hardware              (CPU, memory, disks)  |
+---------------------------------------------+
```

Programs never drive the hardware directly. They ask the OS, through system calls.

## The OS's jobs

The lecture lists six:

1. **Process management:** create, schedule and end programs in execution.
2. **Process synchronisation:** coordinate processes that share data (lesson 6).
3. **Memory management:** decide which process uses which part of memory.
4. **CPU scheduling:** decide which ready process runs next (lesson 5).
5. **File management:** organise data on storage devices.
6. **Security:** keep processes and users from harming each other.

## Components

- **Kernel:** the core that manages CPU, memory and devices. Linux uses a large *monolithic* kernel with loadable modules. The lecture calls Windows and macOS "layered"; more precisely,
  both have *hybrid* kernels: Windows NT puts a microkernel-style core and most services in one kernel space, and macOS's XNU joins the
  Mach microkernel with BSD code.
- **Device drivers:** translate the kernel's general requests into commands for one specific device.
- **File system:** organises files and folders on a disk. Examples are FAT32, exFAT, NTFS, HFS+ and ext4.
- **User interface:** a command line (CLI) or a graphical interface (GUI).

## A short history

| period | development |
|---|---|
| late 1940s | ENIAC, UNIVAC: no OS; programs run directly on the machine |
| 1950s | first batch systems, such as GM-NAA I/O on IBM machines |
| 1960s | time sharing (MIT's CTSS): many users share one computer |
| 1970s | UNIX (Bell Labs): multi-user, multitasking, portable; CP/M on microcomputers |
| 1980s | graphical interfaces: Macintosh, Windows |
| 1990s–2000s | open-source Linux and BSD; later Android and iOS |

## Types of operating systems

| type | built for | examples from the lecture |
|---|---|---|
| real-time | strict deadlines | VxWorks, FreeRTOS |
| embedded | appliances, cars, machines | Embedded Linux |
| mobile | phones, tablets | Android, iOS |
| server / network | services to clients | Windows Server, Linux |
| distributed | many machines acting as one | Amoeba, Plan 9 |
| desktop (standalone) | one user's computer | Windows, macOS, Ubuntu |

The categories overlap. A Linux kernel sits under four of the rows: embedded, mobile (Android), server and desktop.

## Memory management

The goals are to give each process the memory it needs, keep processes out of each other's memory (**protection**), and let them share memory on purpose (**sharing**).

### Paging, with one correction

**Paging** splits a process's logical address space into fixed-size **pages** and physical memory into frames of the same size. A **page table** records which frame holds each page.

The lecture swaps the two words: it says *physical* memory is divided into pages and *logical* memory into frames. The standard terms are the other way round. **Pages are logical; frames are physical.**

To translate a logical address with page size P:

```
page   = address // P
offset = address %  P
physical address = page_table[page] * P + offset
```

Example: P = 1 024 bytes, page table [5, 2, 7]. Logical address 2 100 is page 2, offset 52. Page 2 sits in frame 7, so the physical address is 7 × 1 024 + 52 = 7 220.

Paging removes **external fragmentation** (unusable gaps between blocks). It can waste part of a process's last page, which is **internal fragmentation**.

### Contiguous allocation and first fit

Without paging, each process needs one unbroken block. A simple rule is **first fit**: scan the free blocks ("holes") in address order and use the first one that is big enough. Example: holes of 100, 500, 200, 300 and 600 KB; requests of 212, 417, 112 and 426 KB.

- 212 → the 500 hole (leaves 288)
- 417 → the 600 hole (leaves 183)
- 112 → the 288 that remains of the 500 hole (leaves 176)
- 426 → no hole is big enough: the request waits

Over 900 KB stays free in total, but split into pieces. That is external fragmentation.

A smaller slip: the lecture lists "linked allocation" as a way to allocate memory. Linked allocation is usually a **file-system** method, where each disk block points to the next block of the file.

> **Takeaway:** the OS is the layer that shares hardware safely. In memory, pages are logical and frames are physical.
