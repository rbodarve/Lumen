---
id: w52-01-dhcp-on-a-cisco-router
title: "DHCP on a Cisco router: Lab 6S worked"
week: 52
order: 1
minutes: 40
objectives:
  - explain the four DHCP messages (DORA) and why the first two are broadcasts
  - configure a Cisco router as a DHCP server with an excluded range, a pool, a network and a default router
  - count the addresses a pool can lease and check the bindings with show commands
  - say what Lab 6S leaves out (routing between the offices, the clock rate on the serial link)
sources:
  - {id: nu-ctbasntl, scope: "Week 13/Laboratory Activity 6S (DHCP).pdf (diagram: MAIN_OFFICE 172.16.0.0/16, reserved .0.1-.0.100; BRANCH_OFFICE 172.31.0.0/16, reserved .0.1-.0.50; serial link 200.201.202.4/30 with .5 and .6; Task 1 router settings; Tasks 2-4 show running-config, show ip interface brief, show ip dhcp binding)"}
verified: false
---
# DHCP on a Cisco router: Lab 6S worked

## Why DHCP

Lesson 05 of week 51 configured addresses by hand. That works for two routers. It does not work for 300 laptops that come and go. The Dynamic Host Configuration Protocol (DHCP) lets a server lend each host an address, a mask, a default gateway and DNS servers. The loan is a **lease**: it ends after a set time unless the host renews it.

## The four messages: DORA

A new host has no address. It cannot send to a server it does not know. So it starts with a broadcast.

```text
  host (0.0.0.0)                          DHCP server
      |--- 1 DISCOVER  (broadcast) ------------->|   "any server out there?"
      |<-- 2 OFFER     (address 172.16.0.101) ---|   "you may have this one"
      |--- 3 REQUEST   (broadcast) ------------->|   "I take the offer from server X"
      |<-- 4 ACK       (lease starts) -----------|   "it is yours for the lease time"
```

- The client uses UDP port 68 and the server UDP port 67.
- DISCOVER goes from 0.0.0.0 to 255.255.255.255, because the host has no address yet.
- REQUEST is also a broadcast. Two servers may have made offers, and the broadcast tells the losing server to take its offer back.
- Routers do not forward broadcasts. So the server must sit on the same LAN as the hosts, or the router must relay the messages (`ip helper-address`). In Lab 6S each router serves its own LAN, so no relay is needed.

## The Lab 6S network

```text
  PC0 PC1 PC2                                                  PC3 PC4 PC5
     \ | /                                                        \ | /
    Switch0 --Fa0/0 [MAIN_OFFICE] Se0/0/0 ==== Se0/0/0 [BRANCH_OFFICE] Fa0/0-- Switch1
   172.16.0.0/16   .1             .5   200.201.202.4/30   .6            .1   172.31.0.0/16
   reserved .0.1 - .0.100                                     reserved .0.1 - .0.50
```

Both LANs are /16 networks inside the private block 172.16.0.0/12. The serial link uses a /30: its two usable addresses are .5 and .6, and .7 is the broadcast.

## Configuring the server

The non-DHCP settings repeat week 51 lesson 05: hostname, line passwords with `login`, `exec-timeout 4 0` (MAIN) or `exec-timeout 3 0` (BRANCH), `enable password` (not `enable secret`, because the lab says "without encryption"), no `service password-encryption`, `no ip domain-lookup`, and `banner motd`.

The DHCP part on MAIN_OFFICE:

```text
MAIN_OFFICE(config)# ip dhcp excluded-address 172.16.0.1 172.16.0.100
MAIN_OFFICE(config)# ip dhcp pool MAIN_LAN
MAIN_OFFICE(dhcp-config)# network 172.16.0.0 255.255.0.0
MAIN_OFFICE(dhcp-config)# default-router 172.16.0.1
MAIN_OFFICE(dhcp-config)# exit
```

| Command | What it does |
|---|---|
| `ip dhcp excluded-address A B` | never lease A to B; this is the "reserved" range on the diagram |
| `ip dhcp pool NAME` | create a pool and enter its sub-mode; the name is local |
| `network N MASK` | lease addresses from N with this mask |
| `default-router G` | the gateway the clients receive; here the router's own Fa0/0 address |
| `dns-server D` | optional; Lab 6S does not ask for it |
| `lease D H M` | optional; the IOS default is one day |

The excluded range is a global command, not part of the pool. Put it in before the PCs ask. Otherwise the router can lease an address you meant to keep, such as a printer's or a server's static address. The server does not know which addresses you typed in by hand on other devices.

BRANCH_OFFICE is the same with 172.31.0.0, gateway 172.31.0.1 and exclusion 172.31.0.1 to 172.31.0.50.

On each PC, choose DHCP in IP Configuration. The first PC usually gets the lowest free address, 172.16.0.101.

## How many addresses can each pool lease?

A /16 has 2^16 − 2 = 65,534 usable addresses. MAIN excludes 100 of them, so it can lease 65,434. BRANCH excludes 50, so it can lease 65,484. Python's `ipaddress` module confirms both counts [ran]. Each office has three PCs, so a /16 is far more than it needs. A /16 is fine in a lab and wasteful in a real design (week 51 lesson 03, VLSM).

## The three checks (Tasks 2-4)

| Command | What to look for |
|---|---|
| `show running-config` | the passwords appear in plain text; the pool, the network and the default-router lines are present |
| `show ip interface brief` | Fa0/0 and Se0/0/0 are "up up" |
| `show ip dhcp binding` | one line per PC: its leased address, its MAC (client ID) and the lease end |

Two more commands help when a PC shows a 169.254.x.x address (it gave up and chose its own link-local address): `show ip dhcp pool` (how many addresses are leased) and `show ip dhcp conflict` (addresses the router found already in use).

## What the lab sheet leaves out

- **The clock rate.** One end of a serial cable is the DCE, and the DCE end must set the speed with `clock rate 64000`. Without it the serial link stays "up down", and Task 3 asks for "up up". `show controllers serial 0/0/0` tells you which end is the DCE.
- **Routing between the offices.** Each router knows its own LAN and the /30 link, and nothing else. PC0 cannot ping PC3 until each router has a route to the other LAN, for example `ip route 172.31.0.0 255.255.0.0 200.201.202.6` on MAIN. The lab only checks bindings, so it never notices.
- **The banner.** "Unauthorize access" should read "Unauthorized access". Copy the required text exactly if a checker compares it, but know the correct spelling.

## Summary

- DORA: Discover and Request are broadcasts; Offer and Ack carry the lease. UDP 67 is the server, 68 the client.
- IOS server: `ip dhcp excluded-address`, then a pool with `network` and `default-router`.
- MAIN can lease 65,434 addresses and BRANCH 65,484.
- Check with `show ip dhcp binding`. Set the clock rate on the DCE end, and add routes if the offices must talk.
