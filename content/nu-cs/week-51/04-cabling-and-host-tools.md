---
id: w51-04-cabling-and-host-tools
title: "Lab work: Packet Tracer, Ethernet cabling, ipconfig, ping and tracert"
week: 51
order: 4
minutes: 35
objectives:
  - wire T568A and T568B ends and choose straight-through, crossover or rollover for a pair of devices
  - read ipconfig output and check that a host's gateway is on its own subnet
  - use ping in a fixed order to locate a connectivity fault
  - explain how tracert finds each router with the TTL field
sources:
  - {id: nu-ctbasntl, scope: "Week 2/Laboratory Activity 1.pdf (SkillsForAll account, Getting Started with Cisco Packet Tracer, installing Packet Tracer); Week 4/Reference_CTBASNTL_NetAcadSelfPacedCourses.pdf (the three self-paced courses and their certificates); Week 6/Laboratory Activity 3.pdf (coaxial, twisted pair and fibre; copper properties; cabling tools; T568A and T568B; straight-through, crossover and rollover; the eight crimping steps); Week 7/Laboratory Activity 4.pdf (ipconfig and ipconfig /all; ping to a host, the gateway, servers, loopback, hostnames and web sites; tracert)"}
verified: false
---
# Lab work: Packet Tracer, Ethernet cabling, ipconfig, ping and tracert

The networking course runs its labs in Cisco Packet Tracer, a free network simulator. Lab 1 sets it up: make an account on Cisco's SkillsForAll site, do the "Getting Started with Cisco Packet Tracer" activity, and install the program. The week 4 reference adds three free self-paced Networking Academy courses, each with a certificate: Computer Hardware Basics, Networking Basics, and Network Devices and Initial Configuration.

Packet Tracer needs a Cisco account to log in. After that, the simulator runs on your own machine. This lesson covers the two labs that need real hardware or a real PC: cabling (lab 3) and the Windows network commands (lab 4).

## Cables

Lab 3 names three guided media (week 50, lesson 6 covers them in more depth):

- **coaxial**: a centre conductor, an insulator, a braided shield, an outer jacket;
- **twisted pair**: pairs of insulated copper wires twisted together, unshielded (UTP) or shielded (STP);
- **fibre**: a glass or plastic core that carries light.

Two of the lab's descriptions need fixing.

- It says one wire of a twisted pair carries the signal and the other is a ground reference. Ethernet uses differential signalling: both wires carry the signal, one inverted. The receiver takes the difference. Noise hits both wires alike and cancels out. The twist keeps the two wires equally exposed to noise.
- It says light at the critical angle "refracts at 90 degrees". Fibre works by total internal reflection: light that meets the core–cladding boundary at more than the critical angle reflects back into the core. At exactly the critical angle, the refracted ray runs along the boundary.

## T568A and T568B

An RJ45 plug has eight pins. Two standards fix which coloured wire goes to which pin (W = white stripe):

```text
pin      1    2    3    4    5    6    7    8
T568A    GW   G    OW   Bl   BlW  O    BrW  Br
T568B    OW   O    GW   Bl   BlW  G    BrW  Br
```

The two differ only in swapping the green and orange pairs. 10 and 100 Mb/s Ethernet use pins 1, 2 (one pair) and 3, 6 (the other). Gigabit Ethernet uses all four pairs.

Three cables come from these ends:

| cable | ends | use |
|---|---|---|
| straight-through | same standard both ends (B–B) | unlike devices: PC to switch, router to switch |
| crossover | T568A one end, T568B the other | like devices: PC to PC, switch to switch, PC to router |
| rollover | pins reversed, 1↔8, 2↔7 … | PC serial port to a Cisco console port |

The rule for straight vs crossover: a PC and a router both transmit on pins 1, 2. A switch transmits on 3, 6. If both ends transmit on the same pins, a crossover cable must swap them. So PC to router is a crossover, a case the lab's examples leave out.

Most equipment made after about 2000 has auto-MDIX: the port detects the cable and swaps the pairs itself. Nearly all gigabit ports support it. So in practice a straight-through cable works almost everywhere. Packet Tracer still follows the old rule, and exams ask for it.

The lab's crimping steps in short: strip the jacket, untwist and sort the pairs, trim to about 1.25 cm, push the wires to the end of the plug in order with the tab facing down, check the jacket sits inside the plug, crimp, then test with a cable tester.

## ipconfig

On Windows, `ipconfig` shows each adapter's IP address, mask and default gateway. `ipconfig /all` adds the host name, the MAC address, the DHCP server and lease times, and the DNS servers.

Two checks from lab 4:

- **The gateway must be on the host's subnet.** AND both with the mask (lesson 01). If the results differ, the host cannot reach its gateway, so it cannot reach any other network.
- **The first three bytes of a MAC address name the maker.** This is the organisationally unique identifier (OUI). Machines bought together often share it.

## ping in order

`ping` sends ICMP echo requests and waits for echo replies. The lab says ping "uses the ICMP echo reply feature"; strictly, it sends requests and the target answers with replies. Windows sends four by default.

Ping in this order. The first one that fails tells you where the fault is:

```text
1. ping 127.0.0.1        the host's own TCP/IP stack
2. ping own IP address   the network adapter
3. ping default gateway  the local network and the router
4. ping a remote IP      routing beyond the router
5. ping a name           DNS
```

If step 4 works but step 5 fails, the network is fine and name resolution is broken.

A failed ping does not prove a host is down. Many hosts and firewalls drop ICMP on purpose. Lab 4 shows this: one large web site's name resolves, but its servers do not answer pings.

## tracert

`tracert` (Windows) or `traceroute` (Linux, macOS) lists the routers on the path. It uses the IP time-to-live (TTL) field. Each router subtracts 1 from the TTL. A router that brings it to 0 drops the packet and sends back an ICMP "time exceeded" message from its own address.

So tracert sends probes with TTL 1, then 2, then 3. Probe n dies at router n, which reveals that router's address. On Windows the probes are ICMP echo requests, as lab 4 says, but only the destination answers with an echo reply; every router before it answers with "time exceeded". Windows sends three probes per hop, which is why each line has three times. A `*` means no answer within the timeout; that router may simply not send "time exceeded".

## Dated parts of lab 4

The lab was written for Windows NT, 2000 and XP and dial-up. Two parts no longer apply:

- **WINS** resolved NetBIOS names on old Windows networks. Today, a hostname ping on a LAN works through DNS or link-local multicast name resolution.
- **The Start-menu path** has changed: on current Windows, press Win+R and type `cmd`.

## Summary

- T568A and T568B swap the green and orange pairs.
- Straight-through cables join unlike devices; crossover cables join like devices; rollover cables reach the console. Auto-MDIX makes the first two interchangeable on modern gear.
- The gateway must be on the host's own subnet.
- Ping loopback, own address, gateway, remote address, then a name; the first failure locates the fault.
- tracert raises the TTL one hop at a time and collects "time exceeded" replies.
