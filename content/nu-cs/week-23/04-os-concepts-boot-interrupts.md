---
id: w23-04-os-concepts-boot-interrupts
title: "OS concepts: categories, booting, kernel mode and interrupts"
week: 23
order: 4
minutes: 40
objectives:
  - classify operating systems along the three axes in Module 1
  - contrast cooperative and preemptive multitasking
  - list the six steps of the boot procedure and the roles of BIOS and UEFI
  - explain kernel mode, user mode, polling, interrupts and traps
sources:
  - {id: nu-ccopsysl, scope: "Week 7/Module_01.pdf (OS features, categories, boot procedure, process and service management, memory and I/O management, interrupts, security, history)"}
  - {id: nu-ccopsysl, scope: "Week 8/Module_02.pdf (modern client and server operating systems: Windows, UNIX-like, macOS)"}
verified: false
---
# OS concepts: categories, booting, kernel mode and interrupts

Modules 1 and 2 come from a textbook-style course on client and server operating systems. They fill in what happens **around** scheduling: how an OS is classified, how it starts, and how it talks to devices.

## Three ways to classify an OS

| axis | one end | other end |
|---|---|---|
| tasks | **single-tasking**: one process at a time (early iOS, many embedded devices) | **multitasking**: rapid switching between loaded processes |
| users | **single-user**: one person signed in at a time (Windows client versions, arguably) | **multiuser**: many users with their own processes (Linux/UNIX, Windows Server via RDP) |
| timing | **general-purpose**: good average performance | **real-time** (RTOS): predictable worst-case response times |

Real-time systems are called **deterministic**: their worst-case response time can be calculated in advance. A robot arm or a power grid controller needs a guaranteed deadline, not a good average.

## Cooperative and preemptive multitasking

- **Cooperative:** the OS gives a process the CPU and waits until it gives the CPU back. One badly written program can freeze the whole machine. Early Windows versions worked this way.
- **Preemptive:** the OS stays in control. A timer interrupt, a higher-priority task or an expiring time slice can replace the running process at any moment.

This is the same distinction as non-preemptive and preemptive scheduling (week 22, lesson 5, and lesson 1 of this week), seen from the OS designer's side. Round Robin needs preemptive multitasking.

## The boot procedure

```
1. power on ──> 2. CPU starts ──> 3. firmware runs (POST, init devices)
                                              |
6. OS processes and services start <── 5. OS loaded into RAM <── 4. firmware finds the OS
```

- **Firmware** lives in non-volatile memory (flash on modern machines) and survives power-off.
- The **BIOS** (older) and **UEFI** (newer) are firmware. They test hardware (the **POST**, power-on self-test), initialise devices, offer a setup screen, and locate the **bootloader**.
- The bootloader loads the kernel. The kernel then starts the rest of the OS.

One line in Module 1 says the BIOS startup program ends with "the main operating system is loaded onto the hard disk". The OS is loaded **from** the disk **into** RAM, which is step 5 of the module's own list.

## Kernel mode and user mode

The CPU has (at least) two privilege levels:

- **Kernel mode:** full access to hardware and to **privileged instructions** (configuring interrupts, timers and I/O devices, and switching modes).
- **User mode:** only the process's own memory; I/O must be requested from the OS.

A program crosses from user to kernel mode through a **system call**, implemented with a software interrupt called a **trap**. This boundary is what lets the OS protect processes from each other (week 22, lesson 4).

## Talking to devices: polling and interrupts

- **Polling:** the OS asks each device in turn whether it needs attention. This is simple, but it wastes CPU time when devices are idle and reacts late when they are busy.
- **Interrupts:** the device signals the CPU on an **IRQ line**. The CPU pauses, runs the matching **interrupt service routine** (ISR), then resumes.

Further interrupt details from Module 1:

- Interrupts have **priorities**; the system timer is near the top.
- An ISR can **mask** (temporarily ignore) interrupts of equal or lower priority.
- **Non-maskable interrupts** (NMIs) cannot be masked. They signal serious hardware problems, such as memory errors or a watchdog timer firing.

Module 1 lists divide-by-zero as an NMI. In most architectures, divide-by-zero is a CPU **exception** (a fault raised by the instruction itself), not an NMI from hardware.

**A quick cost comparison.** A device produces 50 events per second. Polling it 1 000 times a second at 2 µs per check costs 2 ms of CPU per second. Interrupts at 5 µs per event cost 0.25 ms. Polling only wins when events arrive almost as often as you poll; very fast network cards sometimes switch to polling under heavy load for that reason.

## Processes and services

A **process** is a program loaded into memory and run by the CPU. Each gets a **process ID** (PID). A **service** (a *daemon* on UNIX) is a background process with no user interface. A process is usually created by the bootloader, by the OS or by another process. New processes therefore form a tree: on Linux, every user process descends from PID 1, the first process the kernel starts.

## Modern operating systems (Module 2)

Module 2 surveys client and server lines: Windows from 95 to 10 and Server 2019, UNIX and UNIX-like systems (Linux, the BSDs) and Apple's line from Mac OS to macOS. Read it as a timeline. The version details are reference material; the concepts in this lesson apply to all of them.

> **Takeaway:** the OS starts from firmware, runs in a privileged mode, and learns about the world through interrupts. Everything else builds on those three facts.
