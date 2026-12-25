---
id: w02-06-psu-bios-builds
title: "Power supply, BIOS/UEFI and choosing a build on a budget"
week: 2
order: 6
minutes: 45
objectives:
  - size a power supply from the system's load and compute wall power from the efficiency rating
  - describe what the firmware does from power-on to the operating system (POST, boot loader, setup)
  - compare legacy BIOS with UEFI, and decide when a firmware update is worth the risk
  - turn a user's needs and budget into a justified parts list
sources:
  - {id: nu-cthasopl, scope: "Week 9/5. Power Supply.pdf: what a PSU does, 80 Plus efficiency, modular types, power rating, overload protection, recommendations"}
  - {id: nu-cthasopl, scope: "Week 9/6. BIOS.pdf: booting, four BIOS functions, legacy BIOS vs UEFI, setup utility, when to update"}
  - {id: nu-cthasopl, scope: "Week 9/Case Study 1.pdf: five specification scenarios (office upgrade, tight budget, lab for Android Studio, 20 PCs for 300,000 pesos, startup of 5)"}
verified: false
---
# Power supply, BIOS/UEFI and choosing a build on a budget

This lesson finishes the hardware tour with the part that powers everything and the firmware that starts
everything. Then it puts all six lessons together to choose real builds.

## The power supply unit (PSU)

The PSU converts mains **AC** (230 V in the Philippines) into the low **DC** voltages the parts use:
12 V for the CPU and GPU, plus 5 V and 3.3 V. Quality varies with the components inside, and a bad PSU
can damage everything else.

**Power rating** is the most the PSU **can** deliver. It is not what it always draws. A 1000 W PSU in a
system that needs 300 W supplies 300 W. If the system asks for more than the rating, overload protection
shuts it down.

**Efficiency (80 Plus)**: some power is lost as heat. Efficiency = DC out / AC in.

$$\text{wall power} = \frac{\text{system load}}{\text{efficiency}}$$

A 600 W load on an 80%-efficient unit pulls 600 / 0.80 = **750 W** from the wall. 150 W becomes heat.
At 90% (roughly 80 Plus Gold at half load), the same load pulls about 667 W. Higher tiers (Bronze, Silver,
Gold, Platinum, Titanium) mean less waste, less heat and less fan noise.

**Sizing**: add up the main parts' power (CPU TDP/PPT + GPU board power + about 50-100 W for everything
else). Then add **30-50% headroom** for load spikes and future upgrades. Most PSUs are also most efficient
around half load. The course slides suggest at least 850 W. That fits a high-end gaming build, but it is far
more than an office PC needs. Size from the actual parts.

**Cabling**: non-modular (all cables fixed), semi-modular (main cables fixed, others detachable), fully
modular (all detachable: cleaner builds, higher price).

## Firmware: from power button to operating system

At power-on, RAM is empty and the CPU has nothing to run. It starts executing firmware stored in a flash
chip on the motherboard. This is **bootstrapping**, or booting. The firmware has four classic jobs:

```
 power on ─► 1. POST ─────────► 2. find a boot device ─► load boot loader ──► OS starts
             (test CPU, RAM,     (order set in setup)      (hands control over)
              video; beep codes
              if something fails)
             3. basic drivers (keyboard, display, disks) serve steps 1-2 and the boot loader
             4. SETUP utility (on a key press: Del, F2, F10, Esc...)
```

1. **POST** (power-on self-test) checks the essential hardware. Beep codes or LEDs report failures.
2. **Boot loader search**: it walks the boot order to find a device with an operating system.
3. **Basic drivers**: enough control of the keyboard, display and disks to boot.
4. **Setup utility**: boot order, date/time, passwords, memory profiles (XMP/EXPO), fan curves, CPU voltage.

**Legacy BIOS vs UEFI**

| | Legacy BIOS | UEFI |
|---|---|---|
| Code | 16-bit, from the 1980s PC | 32/64-bit, modular |
| Disks | MBR partitions, boot disk up to 2 TB | GPT partitions, huge disks |
| Security | none | **Secure Boot**: only signed boot loaders run (Windows 11 requires a Secure Boot-capable PC) |
| Interface | text menus | often graphical, with mouse support |

People still say "BIOS" for both. Modern PCs use UEFI, sometimes with a legacy compatibility mode (CSM).

**Updating firmware** ("flashing") is not routine. A power cut during a flash can leave the board unbootable.
Update only for a reason:

- **Compatibility**: you need support for a newer CPU or memory.
- **Stability**: you traced crashes to a bug the update fixes.
- **Features**: for example Resizable BAR for a GPU.
- **Security**: the update fixes a known vulnerability.

## Choosing a build: from needs to parts

All six lessons meet here. Use a fixed method, so every recommendation can be justified:

1. **Workload**: what software, and how many users? Find the software's documented requirements.
2. **Bottleneck first**: spend where the workload is limited. Many cores for compiling. GPU for 3D or ML.
   RAM capacity for Android Studio and VMs. Any SSD for general responsiveness.
3. **Budget per seat**: total / seats. For example, 300,000 pesos / 20 PCs = 15,000 pesos per PC.
   Subtract the peripherals and OS licence first, if they are needed.
4. **Compatibility check**: socket, chipset, RAM type, form factor, PSU connectors (lessons 4-5).
5. **Headroom**: RAM slots and PSU capacity for later upgrades, often cheaper than a new PC.

Example: Android Studio's requirements list 8 GB RAM as the **minimum**. Real use with an emulator wants
16 GB, so a lab should plan for 16 GB, plus an SSD and a CPU with virtualisation support. Checking the
vendor's requirements and then adding margin is the professional habit.

## Summary

- PSU: AC → DC. Rating = maximum, not constant draw. Wall power = load / efficiency. Size from parts + 30-50% headroom.
- Firmware boots the PC: POST → boot device → boot loader → OS. The setup utility opens with a key at start-up.
- UEFI replaces legacy BIOS: GPT, large disks, Secure Boot. Flash firmware only for a concrete reason.
- Build choice: workload → bottleneck → budget per seat → compatibility → headroom.
