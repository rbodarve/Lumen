---
id: w51-02-custom-subnet-masks
title: "Custom subnet masks: borrowing bits for subnets and hosts"
week: 51
order: 2
minutes: 35
objectives:
  - choose how many host bits to borrow for a needed number of subnets
  - check that the remaining host bits still give enough usable hosts
  - fill in a custom-mask answer sheet with mask, subnets, addresses and usable hosts
  - explain the subnet-zero rule and why most modern networks no longer follow it
sources:
  - {id: nu-ctbasntl, scope: "Week 2/ip_addressing_and_subnetting_workbook-student-v2.0.pdf (subnet and host formulas page; Custom Subnet Masks problems 1-16 with the worked problem 1; the Number of Subnets / Number of Hosts chart)"}
verified: false
---
# Custom subnet masks: borrowing bits for subnets and hosts

A default mask gives one big network per class. Subnetting splits it into smaller networks by moving the mask boundary to the right. Each bit the mask takes from the host part is a "borrowed" bit.

## Two formulas

Borrow s bits and leave h host bits. Then:

- number of subnets = 2^s
- addresses per subnet = 2^h
- usable hosts per subnet = 2^h − 2 (network and broadcast are reserved)

For a class C network, s + h = 8. For class B, s + h = 16. For class A, s + h = 24.

The workbook's chart lays this out as two rows of powers of two that run in opposite directions:

```text
bits borrowed   1    2    3    4    5    6    7
subnets         2    4    8   16   32   64  128
addresses     128   64   32   16    8    4    2   (class C, last octet)
mask octet    128  192  224  240  248  252  254
```

Each step right doubles the subnets and halves the subnet size. The mask octet is the running sum of the bit values borrowed: 128 + 64 + 32 + 16 = 240.

## Choosing the mask

Given a needed number of subnets:

1. Find the smallest s with 2^s ≥ needed subnets.
2. Add s to the default prefix. That is the custom prefix.
3. Check the host side: 2^h − 2 must cover the needed hosts. If not, the network is too small for the request.

Worked problem 1 from the workbook: 14 subnets and 14 hosts from 192.10.10.0.

- Class C, default /24.
- 2^4 = 16 ≥ 14, so borrow 4 bits. The custom prefix is /28: 255.255.255.240.
- h = 4: 16 addresses per subnet, 14 usable. 14 hosts fit exactly.

More cases from the workbook's list, checked in Python:

| network | needed | borrow | mask | subnets | usable per subnet |
|---|---|---|---|---|---|
| 165.100.0.0 (B) | 1000 subnets, 60 hosts | 10 | 255.255.255.192 (/26) | 1024 | 62 |
| class C | 6 subnets, 30 hosts | 3 | 255.255.255.224 (/27) | 8 | 30 |
| class A | 126 subnets, 131,070 hosts | 7 | 255.254.0.0 (/15) | 128 | 131,070 |
| class B | 2000 subnets, 15 hosts | 11 | 255.255.255.224 (/27) | 2048 | 30 |
| class C | 3 subnets, 45 hosts | 2 | 255.255.255.192 (/26) | 4 | 62 |

The class A row is exact on the host side: 24 − 7 = 17 host bits, and 2^17 − 2 = 131,070.

Sometimes the request gives only hosts. Then work from the other end: find the smallest h with 2^h − 2 ≥ needed hosts, and the prefix is 32 − h. For 25 hosts, h = 5 (30 usable), so /27. Note the −2: 30 hosts fit in /27, but 31 hosts need /26.

## The subnet-zero rule

The workbook gives a second formula, 2^s − 2 subnets. It drops the first subnet (all borrowed bits 0) and the last (all 1).

The reason is old routing. Classful routing protocols such as RIP version 1 send no mask with a route. So a router could not tell 192.10.10.0/28 (subnet zero) from 192.10.10.0/24 (the whole network). The same problem hit the all-ones subnet and the network's broadcast.

Classless protocols (RIP v2, OSPF, EIGRP, BGP) send the mask with every route, so the ambiguity is gone. RFC 1878 (1995) already treated both subnets as usable, and Cisco routers have used subnet zero by default since IOS 12.0. Use 2^s unless a question says "no subnet zero" or names a classful protocol. The workbook itself uses 2^s, as its worked problem 1 shows: 16 subnets, not 14.

## Where the workbook slips

- The custom-mask introduction says 192.100.10.0 is split into "five" subnets and names five that start at .16. A /28 mask makes 16 subnets, and the range list on the same page does start at .0. So the five are an example, not the count. That first range is also misprinted as starting at 192.10.10.0.
- The page on the zero and broadcast subnets writes a broadcast as 195.223.255, which is missing an octet (195.223.50.255).

## Summary

- Borrowing s bits gives 2^s subnets of 2^h addresses, 2^h − 2 usable.
- Pick the smallest s that covers the subnets, then check the hosts still fit.
- For a host count, pick the smallest h with 2^h − 2 ≥ hosts; the prefix is 32 − h.
- 2^s − 2 subnets is a classful-era rule; modern routers use subnet zero.
