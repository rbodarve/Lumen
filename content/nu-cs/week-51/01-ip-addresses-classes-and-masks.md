---
id: w51-01-ip-addresses-classes-and-masks
title: "IPv4 addresses: binary, classes, private ranges and masks"
week: 51
order: 1
minutes: 35
objectives:
  - convert a dotted-decimal IPv4 address to binary and back
  - name the class, default mask and leading bits of an address, and say why classes are historical
  - find the network address by ANDing an address with its mask, and write the mask as a prefix length
  - decide whether an address is usable on a host, and give the reason when it is not
sources:
  - {id: nu-ctbasntl, scope: "Week 2/ip_addressing_and_subnetting_workbook-student-v2.0.pdf (inside front cover: address classes, leading bits, private ranges, default masks; binary conversion pages; ANDing pages; Valid and Non-Valid IP Addresses section; IP Address Breakdown table)"}
verified: false
---
# IPv4 addresses: binary, classes, private ranges and masks

Week 51 continues the Basic Networking course with the course's subnetting workbook. This lesson covers the first part of the workbook: what an address is made of. Lessons 02 and 03 cover custom masks and subnetting.

## 32 bits in four octets

An IPv4 address is a 32-bit number. People write it as four 8-bit groups (octets) in decimal, separated by dots. Each octet runs from 0 to 255.

The bit values in one octet are 128, 64, 32, 16, 8, 4, 2, 1. To convert 192 to binary, subtract the largest value that fits and repeat: 192 = 128 + 64, so 192 = 11000000.

```text
192      .100      .10       .33
11000000 .01100100 .00001010 .00100001
```

Binary matters because routers do not see the dots. They see 32 bits and a mask that splits them into a network part and a host part.

## Classes: the original split

The first IPv4 design (1981) fixed the split by the leading bits of the address. The workbook's inside cover lists the classes. It gives class A as 1–127 and then reserves 127, so the table shows 1–126. The cover gives leading bits only for A–C; the D and E patterns follow from the ranges:

| class | first octet | leading bits | default mask | prefix |
|---|---|---|---|---|
| A | 1–126 | 0 | 255.0.0.0 | /8 |
| B | 128–191 | 10 | 255.255.0.0 | /16 |
| C | 192–223 | 110 | 255.255.255.0 | /24 |
| D | 224–239 | 1110 | multicast, no mask | |
| E | 240–255 | 1111 | experimental | |

Two first octets are special. 127 is loopback: 127.0.0.1 always means "this machine" and never leaves it. 0 means "this network" and is never a host's network number.

Classes are history. Class A gave one organisation 16 million addresses; class C gave 254, too few for most sites. In 1993 Classless Inter-Domain Routing (CIDR) replaced classes. Under CIDR the mask alone decides the split, at any bit position. The workbook still teaches classes, and exams still ask for them, so learn both. But a router today ignores the class.

## Private ranges

RFC 1918 reserves three ranges that the public internet never routes. Any organisation can use them inside its own network, behind network address translation (NAT):

- 10.0.0.0 – 10.255.255.255 (10/8)
- 172.16.0.0 – 172.31.255.255 (172.16/12)
- 192.168.0.0 – 192.168.255.255 (192.168/16)

A common slip: 172.32.0.1 is public. The private block stops at 172.31.

## Masks and ANDing

A mask is 32 bits: ones for the network part, zeros for the host part. The ones always come first. So a mask is fully described by how many ones it has, the prefix length: 255.255.255.240 is /28.

To find the network an address belongs to, AND each bit of the address with the mask. A 1 in the mask keeps the address bit; a 0 clears it.

```text
address  192.100.10.33   ... 00100001
mask     255.255.255.240 ... 11110000
AND      192.100.10.32   ... 00100000
```

With the default /24 mask, the same address ANDs to 192.100.10.0. With /28 it ANDs to 192.100.10.32. A host uses this test to decide whether a destination is local: same network after ANDing means deliver directly; different means send to the default gateway.

Two addresses in every network are reserved:

- **network address**: host bits all 0, names the network itself;
- **broadcast address**: host bits all 1, reaches every host on it.

Everything in between is assignable to hosts. A network with h host bits has 2^h addresses and 2^h − 2 usable ones.

## Is this address usable?

The workbook ends with a list of address–mask pairs to judge. The test is a short checklist:

1. Is the first octet 0, 127, or 224 and above? Then it is not a host address: "this network", loopback, multicast or experimental.
2. AND with the mask. Is the address the network address? Not usable.
3. Are all host bits 1? It is the broadcast address. Not usable.
4. Otherwise it is a usable host address.

Some worked cases, checked with Python's `ipaddress` module:

| address / mask | result | reason |
|---|---|---|
| 0.230.190.192 /8 | not usable | network 0 is reserved |
| 245.150.190.10 /24 | not usable | class E |
| 135.70.191.255 /23 | not usable | broadcast of 135.70.190.0/23 |
| 200.10.10.128 /27 | not usable | network address of the .128 subnet |
| 135.70.255.255 /19 | not usable | broadcast of 135.70.224.0/19 |
| 93.0.128.1 /19 | usable | host in 93.0.128.0/19 |
| 165.100.255.189 /26 | usable | host in .128–.191, broadcast is .191 |

Two cases depend on which rules you apply:

- **218.35.50.195 /16** and **200.10.10.175 /22** are class C addresses with masks shorter than /24. Classful rules reject them, because a mask may only add bits to the default. Under CIDR they are legal: 200.10.10.175/22 is a host in 200.10.8.0/22 (a supernet, four class C blocks joined).
- **190.35.0.10 /26** is in the first subnet ("subnet zero"). Old classful rules banned subnet zero; lesson 02 explains why and why the ban is gone.

Answer the workbook in its classful terms, but know the CIDR answer is what a modern router does.

## Where the workbook slips

On the ANDing pages, the binary of 255.255.255.0 and 255.255.255.240 shows the second octet as 01111111. That is 127. It should be 11111111.

## Summary

- An IPv4 address is 32 bits; the mask's ones mark the network part.
- Classes fixed the mask by the leading bits; CIDR (1993) replaced them with any prefix length.
- AND address and mask to get the network; host bits all 0 or all 1 are reserved.
- Not usable: network 0, 127, 224 and above, the network address, the broadcast address.
