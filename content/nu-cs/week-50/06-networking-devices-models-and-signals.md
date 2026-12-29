---
id: w50-06-networking-devices-models-and-signals
title: "Networking basics: devices, media, the OSI and TCP/IP models, and signals"
week: 50
order: 6
minutes: 40
objectives:
  - place hubs, bridges, switches and routers on their layers and state what each does to collision and broadcast domains
  - name the seven OSI layers, the four TCP/IP layers and the data unit at each step of encapsulation
  - classify a port number and match common services to their ports and transport protocol
  - encode a bit string with NRZ-L, NRZ-I, Manchester and bipolar AMI
sources:
  - {id: nu-ctbasntl, scope: "Syllabus_CTBASNTL.pdf (course description, outcomes, requirements); Week 2/Data Communications and Computer Network PART 2B.pdf (titled Part IIC: purposes of internetworking devices; LAN and WAN devices; repeater, hub, bridge, switch, router, gateway, modem, NIC, WIC; guided media: coaxial, twisted pair, power line, fibre; unguided media: radio, microwave, infrared, light); PART 3.pdf (layered model; OSI layers 7 to 1 with protocols, presentation formats, TCP vs UDP, port ranges and examples, MTU, data-link functions; TCP/IP model; encapsulation); PART 4.pdf (digital vs analog signals; transmission impairments and noise types; line coding: unipolar, polar NRZ-L and NRZ-I, RZ, Manchester, differential Manchester, bipolar; parallel vs serial, asynchronous vs synchronous; routing and its metrics; unicast, broadcast, multicast, anycast; assignment questions)"}
verified: false
---
# Networking basics: devices, media, the OSI and TCP/IP models, and signals

Week 50 also starts the Basic Networking course. The syllabus describes it as an introduction to:

- network types (LAN, WAN, wireless) and topologies;
- devices;
- addressing and subnetting, which come in week 51;
- routing;
- the OSI and TCP/IP models;
- security and troubleshooting.

Each week has about 2.7 hours of lectures and 4 hours of lab work. This lesson covers the three opening decks: devices and media, the layer models, and signals.

## Devices, layer by layer

The devices deck lists five purposes for internetworking devices:

1. connect more nodes;
2. extend distance;
3. localize traffic;
4. merge networks;
5. isolate problems.

Where each device sits in the layer model decides what it can do:

| device | layer | what it does | collision domains | broadcast domains |
|---|---|---|---|---|
| repeater | 1 physical | regenerates the signal bit by bit (it does not just amplify) | 1 | 1 |
| hub | 1 physical | multiport repeater: every frame goes out of every port | 1 for all ports | 1 |
| bridge | 2 data link | forwards by MAC address between two segments | 1 per side | 1 |
| switch | 2 data link | multiport bridge: forwards each frame only to the port of its destination MAC | 1 per port | 1 |
| router | 3 network | forwards packets by IP address using a routing table | 1 per port | 1 per port |
| gateway | any | translates between different protocols | — | — |

A **collision domain** is the set of devices whose transmissions can collide on a shared medium. A **broadcast domain** is the set of devices that receive each other's broadcasts. Switches split collision domains. Routers split broadcast domains. This one fact explains why routers sit between LANs.

The deck also covers the modem (it converts between digital data and an analog line signal), the NIC (network interface card, with an RJ-45 port for Ethernet) and the WIC (a card that connects a router to a WAN link).

## Transmission media

**Guided media** carry the signal along a physical path:

- **Twisted pair.** UTP twists the wire pairs to cancel noise and crosstalk. STP adds a foil or mesh shield.
- **Coaxial cable.** Its metal shield blocks interference. Cable TV uses it.
- **Power lines.** Power-line communication modulates data onto the mains wiring.
- **Fibre optic.** Light in glass strands gives the highest bandwidth over the longest distances.

**Unguided media** spread the signal through the air: radio, microwave, infrared and light (laser). Frequency and wavelength are tied by λ = c / f, where c ≈ 3 × 10⁸ m/s:

| signal | frequency | wavelength |
|---|---|---|
| deck's lower radio limit | 3 Hz | ≈ 100,000 km |
| FM radio region | 100 MHz | ≈ 3 m |
| Wi-Fi | 2.4 GHz | ≈ 12.5 cm |
| Wi-Fi | 5 GHz | ≈ 6 cm |
| deck's upper radio / microwave limit | 300 GHz | ≈ 1 mm |

The deck's ranges are consistent with this formula. The general rule: the lower the frequency, the more a signal bends around and passes through obstacles. Higher frequencies travel more in straight lines and are blocked by walls and rain. That is why microwave, infrared and laser links need line of sight. It is also why 5 GHz Wi-Fi is faster but reaches less far indoors than 2.4 GHz.

One line in the deck is misleading. It says high-frequency radio waves "have more power". Transmitter power is a design choice, separate from frequency. What changes with frequency is how the signal propagates and what absorbs it.

## The layer models

Layering splits networking into tasks. Each layer serves the layer above it and talks to its peer layer on the other host.

| OSI layer | job | examples from the deck | data unit |
|---|---|---|---|
| 7 application | interface to user programs | HTTP, HTTPS, FTP, TFTP, SMTP, POP3, Telnet, SSH | data |
| 6 presentation | formats, encoding, encryption | ASCII, EBCDIC, Unicode, JPEG, MPEG | data |
| 5 session | set up, maintain and end sessions | keeping a login alive | data |
| 4 transport | end-to-end delivery, ports, reliability | TCP, UDP | segment (TCP) or datagram (UDP) |
| 3 network | logical addressing and routing | IPv4, IPv6; routers | packet |
| 2 data link | framing, MAC addresses, error detection (FCS) | Ethernet; switches | frame |
| 1 physical | bits as signals on the medium | cables, connectors, radio; hubs | bits |

The TCP/IP model merges these into four layers:

1. **Application:** OSI layers 5–7.
2. **Transport.**
3. **Internet:** IP.
4. **Network access:** OSI layers 1–2.

**Encapsulation.** On the way down, each layer adds a header, and the data link layer also adds a trailer, the frame check sequence. On the way up, each layer removes its own header.

```
data  ──▶ [TCP hdr | data] ──▶ [IP hdr | TCP hdr | data] ──▶ [Eth hdr | IP | TCP | data | FCS] ──▶ bits
          segment              packet                          frame
```

**TCP vs UDP.** TCP is connection-oriented. It opens with a three-way handshake (SYN, SYN-ACK, ACK) and uses sequence numbers, acknowledgements and retransmission. UDP sends independent datagrams with none of that. The deck calls TCP "slow" and UDP "fast". The more accurate contrast is reliability against latency. UDP suits DNS lookups, voice and live video, where a late packet is useless anyway.

**Ports** identify the application on a host (0–65535):

| range | name |
|---|---|
| 0–1023 | well-known |
| 1024–49151 | registered |
| 49152–65535 | dynamic (private, ephemeral) |

Deck examples: FTP 21, SSH 22, Telnet 23, SMTP 25, DNS 53 (UDP and TCP), DHCP 67/68 (UDP), TFTP 69 (UDP), HTTP 80, POP3 110, SNMP 161 (UDP) and HTTPS 443. The deck's assignment asks about 137–139 and 1720. Ports 137–139 are NetBIOS (name, datagram and session services), used by old Windows file sharing. Port 1720 is H.323 call signalling for voice and video calls.

**MTU.** The maximum transmission unit is the largest packet a link carries. On Ethernet it is 1500 bytes.

### Corrections to the deck

- **OSI's name:** OSI is *Open Systems Interconnection*, published by the International Organization for Standardization (ISO). The deck says "Open System Interconnect" and "International Standard Organization".
- **Spelling:** the presentation layer formats data into a "generic" (not "genetic") form, and the EBCDIC code is misspelt "EBCIDC".
- **Error correction:** the deck says the data link layer handles error correction. Ethernet only detects errors, using the FCS, and drops bad frames. Recovery, if any, happens higher up, for example through TCP retransmission.
- **Network access layer:** the deck says this TCP/IP layer is "independent of underlying hardware". It is the reverse. This is the layer that deals with the hardware and the medium; it is the layers above it that are hardware-independent.
- **Deck title:** the file named Part 2B is titled "Part IIC" inside.

## Signals and line coding

**Digital vs analog.** Digital signals take discrete levels, while analog signals vary continuously. Both suffer impairments:

- **attenuation:** loss of strength with distance;
- **dispersion:** pulses spread and overlap;
- **delay distortion:** different frequencies arrive at different times;
- **noise:** thermal, intermodulation, crosstalk and impulse noise.

**Line coding** maps bits to signal levels. The receiver must also recover the sender's clock from the signal, and that is the reason so many schemes exist. For the bits 0 1 0 0 1 1 1 0 (levels +1, 0, −1):

| scheme | rule | levels |
|---|---|---|
| NRZ-L | 1 → +1, 0 → −1 | −1 +1 −1 −1 +1 +1 +1 −1 |
| NRZ-I | flip the level at each 1 (start at −1) | −1 +1 +1 +1 −1 +1 −1 −1 |
| Manchester (IEEE 802.3) | mid-bit transition: 0 = high→low, 1 = low→high | (+1 −1)(−1 +1)(+1 −1)(+1 −1)(−1 +1)(−1 +1)(−1 +1)(+1 −1) |
| bipolar AMI | 0 → 0; each 1 alternates +1, −1 | 0 +1 0 0 −1 +1 −1 0 |

What each scheme buys:

- **NRZ-L** is simple, but a long run of identical bits gives no transitions, so the receiver's clock drifts.
- **NRZ-I** fixes runs of 1s but not runs of 0s.
- **Manchester** has a transition in every bit, so it carries its own clock. The cost is twice the signal rate. Classic 10 Mb/s Ethernet uses it. Some textbooks use the opposite polarity, so always state the convention.
- **Bipolar AMI** gives no DC component, and a violated alternation flags an error.

The deck's line-coding slides have two problems:

- **Polar encoding:** the deck says it comes in "four types", but its list names only two, NRZ and RZ. Manchester and differential Manchester follow on later slides as the other two, so the list itself is incomplete.
- **Manchester:** the deck says it "changes phase when a different bit is encountered". That misstates the rule. The transition always happens in the middle of every bit, and its direction encodes the bit.

**Transmission modes.** Parallel transmission sends a whole group of bits at once over several wires: fast over short distances, but costly in wires. Serial transmission sends one bit at a time. In asynchronous serial transmission, each byte is framed by a start bit (0) and one or more stop bits (1). The deck says timing is unimportant there, but timing still matters within each byte. Synchronous serial transmission sends continuous blocks and relies on a shared clock.

**Routing.** A router chooses among paths using metrics such as hop count, bandwidth, delay and prefix length (the longest matching prefix wins). It falls back on a default route when no specific route matches. Routes are either configured statically or learned dynamically.

Four delivery types:

| type | delivered to |
|---|---|
| unicast | one host |
| broadcast | all hosts in the broadcast domain; routers do not forward broadcasts by default |
| multicast | only the hosts that joined the group |
| anycast | the nearest of several hosts that share one address |

## Summary

- Hubs repeat to every port, switches forward by MAC address, and routers forward by IP address. Switches split collision domains; routers split broadcast domains.
- λ = c / f. Lower frequencies pass through obstacles more easily; higher frequencies need line of sight.
- OSI has 7 layers and TCP/IP has 4. Encapsulation adds a header at each layer and an FCS trailer at layer 2.
- TCP trades latency for reliability; UDP does the reverse. Ports run from well-known (0–1023) through registered (1024–49151) to dynamic (49152–65535).
- Line codes trade simplicity, clock recovery and bandwidth. Manchester carries its clock at twice the signal rate.
