---
id: w51-03-subnetting-an-address
title: "Subnetting an address: ranges, broadcasts and network designs"
week: 51
order: 3
minutes: 40
objectives:
  - list the subnet number, broadcast address and assignable range of the nth subnet with the block-size method
  - design a fixed-mask addressing scheme for a set of LANs and router links with a growth margin
  - explain variable-length subnet masks and allocate subnets largest first
sources:
  - {id: nu-ctbasntl, scope: "Week 2/ip_addressing_and_subnetting_workbook-student-v2.0.pdf (Subnetting problems 1-3 with the worked problem 1 range table; Practical Subnetting problems 1-10 with growth margins and serial links; IP Address Breakdown table)"}
verified: false
---
# Subnetting an address: ranges, broadcasts and network designs

Lesson 02 chose the mask. This lesson lists the subnets that mask creates, then uses the method to address a small network.

## The block size

The last borrowed bit has a value: 128, 64, 32, 16 and so on. That value is the block size, the number of addresses in each subnet. The workbook calls it "the range".

A faster way to get it: block size = 256 − (the mask octet where the boundary falls). For 255.255.255.240, 256 − 240 = 16.

Subnets start at multiples of the block size. For each subnet:

- **subnet number**: the first address;
- **broadcast address**: the last address, one below the next subnet number;
- **assignable range**: everything in between.

## Worked problem 1

192.10.10.0 with mask 255.255.255.240 (/28). Block size 16, so 16 subnets:

```text
subnet  borrowed bits  range                        assignable
  1     0000           192.10.10.0   - .15          .1   - .14
  2     0001           192.10.10.16  - .31          .17  - .30
  3     0010           192.10.10.32  - .47          .33  - .46
  4     0011           192.10.10.48  - .63          .49  - .62
  ...
  8     0111           192.10.10.112 - .127         .113 - .126
  9     1000           192.10.10.128 - .143         .129 - .142
  ...
 13     1100           192.10.10.192 - .207         .193 - .206
 16     1111           192.10.10.240 - .255         .241 - .254
```

The workbook's questions follow straight from this table, and Python's `ipaddress` module agrees:

- the 4th subnet range is .48 to .63;
- the 8th subnet number is .112;
- the 13th subnet broadcast is .207;
- the 9th subnet's assignable addresses are .129 to .142.

There is no need to write all 16 rows. The nth subnet number is (n − 1) × block size, counted from the network address.

## When the boundary is in another octet

Class B 165.100.0.0 with 10 borrowed bits gives /26: mask 255.255.255.192, block size 64 in the fourth octet. The borrowed bits span the third octet and the top two bits of the fourth.

The count rolls over like an odometer. The fourth octet steps 0, 64, 128, 192, then the third octet goes up by one:

```text
   1   165.100.0.0   - 165.100.0.63
   2   165.100.0.64  - 165.100.0.127
   ...
   5   165.100.1.0   - 165.100.1.63
   ...
1024   165.100.255.192 - 165.100.255.255
```

To find subnet n, compute (n − 1) × 64 as one number and spread it over the octets. For n = 1024, 1023 × 64 = 65,472 = 255 × 256 + 192, which is 165.100.255.192.

Problem 3 borrows a single bit: 195.223.50.0/25 gives two subnets of 128 addresses. The first is .0 to .127 (assignable .1 to .126); the second is .128 to .255.

## Practical subnetting: a fixed mask with growth

The workbook's practical problems give a drawing of routers, LANs and serial links, and ask for one mask for all of them, plus a growth margin. The steps:

1. Count the subnets. Every LAN is one; every router-to-router serial link is one too.
2. Add the growth margin to the subnet count and round up.
3. Take the largest LAN, add the same margin to its hosts, round up.
4. Pick a mask that satisfies both counts.
5. Assign subnets from the largest group to the smallest, as the workbook asks.

An example in the workbook's style. Network 10.0.0.0, four LANs (320, 225, 75 and 35 hosts), three serial links, 20% growth:

- subnets: 7 × 1.2 = 8.4, round up to 9. 4 bits give 16 subnets, enough.
- hosts: 320 × 1.2 = 384. 9 host bits give 510 usable, enough.
- mask: /23 (255.255.254.0). It leaves 15 bits for subnets, far more than 4.

The 320-host LAN gets 10.0.0.0/23 (assignable 10.0.0.1 to 10.0.1.254). The next LAN gets 10.0.2.0/23, and so on.

## The waste, and VLSM

The fixed mask gives each serial link a /23: 510 host addresses for a link that uses 2. On a private 10.0.0.0 network nobody minds. On a scarce block it matters.

Variable-length subnet masks (VLSM) give each subnet its own prefix. Classless routing protocols carry the mask, so this works. The rule is: allocate largest first, and start each subnet at a multiple of its own block size. Then no two subnets overlap.

Example: 192.168.1.0/24 for LANs of 100, 50 and 20 hosts and two serial links:

```text
LAN 100 hosts  /25  192.168.1.0   - .127
LAN  50 hosts  /26  192.168.1.128 - .191
LAN  20 hosts  /27  192.168.1.192 - .223
link 1         /30  192.168.1.224 - .227
link 2         /30  192.168.1.228 - .231
```

Addresses .232 to .255 remain free for later. A fixed /25 mask would have given only two subnets here.

A /30 has two usable addresses, one per router end. RFC 3021 (2000) also allows /31 on point-to-point links: two addresses, no network or broadcast, no waste.

## Summary

- Block size = 256 − the interesting mask octet; subnets start at its multiples.
- Subnet number first, broadcast last, assignable in between.
- The nth subnet starts at (n − 1) × block size; carry into the next octet like an odometer.
- Fixed-mask design: count LANs and links, add growth, satisfy both counts with one mask.
- VLSM: a prefix per subnet, largest first, aligned to the block size.
