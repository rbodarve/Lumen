---
id: w02-04-motherboard
title: "The motherboard: form factors, chipset, socket and slots"
week: 2
order: 4
minutes: 40
objectives:
  - describe the motherboard's job and name its main parts
  - compare Mini-ITX, Micro-ATX and ATX form factors
  - check CPU, RAM and case compatibility using socket, chipset, memory type and form factor
  - explain what the CMOS battery, expansion slots and back-panel connectors are for
sources:
  - {id: nu-cthasopl, scope: "Week 6/3. Motherboard.pdf: what a motherboard is, form factors, BIOS, chipset, CPU socket (PGA/LGA), power connectors, RAM slots, CMOS battery, expansion slots, back panel"}
verified: false
---
# The motherboard: form factors, chipset, socket and slots

The **motherboard** is the main circuit board. It delivers power and carries every signal between the
CPU, memory, storage and add-in cards. Every other part either sits on it or plugs into it. That makes
it the part that decides **what fits together**.

## The parts, by job

```
              ┌───────────────── motherboard ─────────────────┐
  24-pin ATX ─┤ power in        CPU SOCKET ◄── 8(+4)-pin CPU   │
              │                    │                           │
              │ RAM SLOTS ◄────────┤ (memory controller in CPU)│
              │                    │                           │
              │ PCIe x16 (GPU) ◄───┤                           │
              │                 CHIPSET ── SATA, extra PCIe,   │
              │ M.2 (SSD)          │       USB, audio, network │
              │ CMOS battery    BIOS/UEFI chip     back panel I/O
              └────────────────────────────────────────────────┘
```

| Part | Job |
|---|---|
| **CPU socket** | holds the CPU; decides which CPUs fit |
| **Chipset** | hub between the CPU and the slower interfaces (extra PCIe lanes, SATA, USB); decides features |
| **RAM slots** | hold memory modules of **one** type (DDR4 **or** DDR5, never both) |
| **Expansion slots (PCIe)** | graphics card, network or capture cards; x16 is the long GPU slot |
| **M.2 / SATA** | storage connectors |
| **Power connectors** | 24-pin main ATX, plus 8-pin (often 8+4) for the CPU |
| **BIOS/UEFI chip** | firmware that starts the computer (lesson 6) |
| **CMOS battery** | small coin cell that keeps the clock and some firmware settings when unplugged |
| **Back panel I/O** | USB, video out (HDMI/DisplayPort), Ethernet, audio |

## Form factors

The **form factor** is the board's size and mounting layout. It fixes which cases it fits.

| Form factor | Size | Strengths | Limits |
|---|---|---|---|
| **Mini-ITX** | 17 × 17 cm | tiny builds | usually 2 RAM slots and 1 PCIe slot; fewer ports |
| **Micro-ATX** | up to 24.4 × 24.4 cm | fits most cases, good value | fewer slots than ATX |
| **ATX** | 30.5 × 24.4 cm | most slots, RAM capacity and ports; overclocking boards | larger case, more cost |

A case lists the form factors it supports. A larger case usually also accepts the smaller boards.

## Socket and chipset: the compatibility pair

The **socket** defines the physical and electrical interface for a CPU family. Two designs:

- **PGA** (pin grid array): pins on the **CPU**, holes in the socket. Bent CPU pins are the classic accident.
- **LGA** (land grid array): pins in the **socket**, flat pads on the CPU. Bent socket pins ruin the board instead.

The **chipset** sets the board's tier. Entry-level chipsets are cheapest. Enthusiast chipsets add
overclocking, more PCIe lanes and more USB ports. The course slides name examples such as AMD A520, B550
and X570, and Intel H610, B660 and Z690. Chipset names change every generation, so learn the tiers, not the
names: entry, mainstream, enthusiast.

**Compatibility checklist** before buying:

1. CPU socket = board socket. The board must also support that CPU generation, sometimes only after a BIOS update.
2. RAM type (DDR4/DDR5) = what the board takes. Count slots and maximum capacity.
3. Board form factor fits the case.
4. Enough PCIe/M.2 slots for your GPU and SSDs.
5. The PSU has the right connectors (24-pin, CPU 8-pin, GPU power).

## CMOS battery

Older systems stored firmware settings in **CMOS** memory, which needs power. The coin cell keeps the
real-time clock and those settings alive while the PC is unplugged. Typical symptoms of a dead battery:
the date resets at each power-on, or settings revert to defaults. Modern boards keep most settings in
flash memory, but still need the battery for the clock.

## Summary

- The motherboard powers and connects everything, and decides what is compatible.
- Socket = which CPUs; chipset = which features; RAM slots = one memory type; PCIe/M.2 = expansion and storage.
- Mini-ITX < Micro-ATX < ATX in size, slots and price. The case must support the form factor.
- PGA puts pins on the CPU, LGA in the socket. The CMOS battery keeps the clock running when unplugged.
