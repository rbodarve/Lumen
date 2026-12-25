---
id: w51-06-vlsm-assignment-and-ipv6
title: "Assignment 7 worked with VLSM, and IPv6 on a Cisco router"
week: 51
order: 6
minutes: 40
objectives:
  - fill in a VLSM addressing table for a two-router network and decide whether the router interface counts as a host
  - write an IPv6 address in full and in its shortest form
  - build an EUI-64 interface ID from a MAC address
  - configure IPv6 on a Cisco router and explain why a single /64 cannot be split into two LANs
sources:
  - {id: nu-ctbasntl, scope: "Week 9/Assignment 7.pdf (diagram: 172.31.103.0/24, routers Branch1 and Branch2, rooms with 27, 25, 14 and 8 hosts, one serial link; the five-row addressing table); Week 11/Laboratory Activity 8.pdf (per-student prefixes 2001:db8:X::/64; ipv6 address on G0/0 and G0/1; ipv6 unicast-routing; PC addresses and gateways; ping; show ipv6 interface brief; optional static route)"}
verified: false
---
# Assignment 7 worked with VLSM, and IPv6 on a Cisco router

## Assignment 7: the network

Assignment 7 gives one diagram and a five-row table. The network block is 172.31.103.0/24. Two routers, Branch1 and Branch2, join over one serial link. Each router has two LANs:

```text
  Room-114 (27 hosts) --+                  +-- Room-407 (8 hosts)
                        Branch1 ==serial== Branch2
  Room-279 (25 hosts) --+                  +-- Room-312 (14 hosts)
```

Four LANs plus one link make the five rows. Each row needs the network address with its prefix, the first and last usable hosts, and the broadcast.

A fixed mask cannot do it. The largest LAN needs a /27 (30 hosts), and a /27 splits a /24 into eight subnets: enough. But then the serial link wastes 28 addresses and the 8-host room wastes 22. The assignment's table asks for CIDR prefixes per row, which points to VLSM (lesson 03).

## Does the router count as a host?

Every LAN also needs an address for its router interface, the hosts' default gateway. Whether the "27 hosts" include it changes the answer for one room.

Room-312 has 14 hosts. A /28 has exactly 14 usable addresses. If the router interface needs one more, 15 addresses do not fit, and the room needs a /27.

Here are both answers, allocated largest first (lesson 03), and checked with Python's `ipaddress` module.

**Counts are PCs only; the router needs its own address (the safe reading):**

| subnet | needs | network | first usable | last usable | broadcast |
|---|---|---|---|---|---|
| Room-114 | 27 + 1 | 172.31.103.0/27 | .1 | .30 | .31 |
| Room-279 | 25 + 1 | 172.31.103.32/27 | .33 | .62 | .63 |
| Room-312 | 14 + 1 | 172.31.103.64/27 | .65 | .94 | .95 |
| Room-407 | 8 + 1 | 172.31.103.96/28 | .97 | .110 | .111 |
| serial link | 2 | 172.31.103.112/30 | .113 | .114 | .115 |

**Counts already include the router:**

| subnet | needs | network | first usable | last usable | broadcast |
|---|---|---|---|---|---|
| Room-114 | 27 | 172.31.103.0/27 | .1 | .30 | .31 |
| Room-279 | 25 | 172.31.103.32/27 | .33 | .62 | .63 |
| Room-312 | 14 | 172.31.103.64/28 | .65 | .78 | .79 |
| Room-407 | 8 | 172.31.103.80/28 | .81 | .94 | .95 |
| serial link | 2 | 172.31.103.96/30 | .97 | .98 | .99 |

The assignment does not say which reading it means. When a count is unclear, assume the gateway needs its own address. A design with one spare address beats a LAN where the last PC cannot get one.

By custom, the router takes the first usable address of each LAN (.1, .33, and so on). The two ends of the serial link take its two usable addresses.

## IPv6 in brief

IPv6 addresses are 128 bits, written as eight groups of four hex digits:

```text
2001:0db8:0001:0000:0000:0000:0000:0001
```

Two rules shorten it, and RFC 5952 makes the short form canonical:

1. Drop leading zeros in each group: `2001:db8:1:0:0:0:0:1`.
2. Replace the longest run of all-zero groups with `::`, once only: `2001:db8:1::1`.

If two runs tie, compress the first. A single zero group stays `0`. So `2001:db8:0:0:1:0:0:1` becomes `2001:db8::1:0:0:1`.

`::` can appear only once, because the reader works out its length from the groups that remain. Two of them would be ambiguous.

2001:db8::/32 is reserved for documentation (RFC 3849). Lab 8's addresses come from it, so they can never clash with a real network.

## Prefixes and EUI-64

A LAN in IPv6 is almost always a /64: 64 bits of network prefix, 64 bits of interface ID. Hosts can build their own interface ID (stateless address autoconfiguration, SLAAC), and SLAAC needs exactly 64 bits.

One way to build it is EUI-64, from the 48-bit MAC address:

```text
MAC              00:0C:29 : 3A:BC:01
split            000C29   |  3ABC01
insert FFFE      000C29 FFFE 3ABC01
flip bit 7       020C29 FFFE 3ABC01      (00 -> 02)
interface ID     20c:29ff:fe3a:bc01
```

The flipped bit is the "universal/local" bit. Cisco routers use EUI-64 with `ipv6 address 2001:db8:1::/64 eui-64`. Modern hosts usually pick random interface IDs instead, so the MAC address does not track them across networks.

Every IPv6 interface also gets a link-local address in fe80::/10, made automatically. Neighbours on the same link use it, and routers advertise from it.

## Lab 8: IPv6 on the router

The lab gives each student a prefix such as 2001:db8:1::/64, then:

1. `ipv6 unicast-routing`: without this, the router does not forward IPv6 or send router advertisements.
2. On G0/0: `ipv6 address 2001:db8:X::1/64`, `no shutdown`.
3. On G0/1: `ipv6 address 2001:db8:Y::1/64`, `no shutdown`.
4. On each PC, a static address (::2) with the router's ::1 as gateway.
5. Ping from PC1 to PC2, and check with `show ipv6 interface brief`.

Three problems with the lab sheet:

- **The prefix is too small.** It assigns each student one /64, then asks for a second, different subnet "from your assigned range" for G0/1. A /64 cannot hold two /64 LANs. The student needs a /48 or /56: 2001:db8:1::/48 holds 65,536 /64 subnets, so G0/0 could use 2001:db8:1:1::/64 and G0/1 2001:db8:1:2::/64.
- **The optional static route is not needed.** Both LANs connect directly to the one router, so it already knows both. A static route matters only for networks behind another router.
- **The cabling.** PC1 and PC2 go straight to the router's ports. Without auto-MDIX that needs a crossover cable (lesson 04).

## Summary

- Assignment 7: VLSM, largest first. Decide whether the gateway counts; for Room-312 it decides /27 vs /28.
- IPv6: 128 bits; drop leading zeros, compress the longest zero run once with `::`.
- LANs are /64. EUI-64 inserts FFFE into the MAC and flips bit 7.
- On IOS, `ipv6 unicast-routing` turns on IPv6 forwarding. Two LANs need two /64 prefixes, so a student needs at least a /56 or /48.
