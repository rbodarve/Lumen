---
id: w51-05-cisco-ios-access-and-passwords
title: "Cisco IOS: console, AUX and VTY lines, passwords and SSH"
week: 51
order: 5
minutes: 40
objectives:
  - move between the IOS command modes and name the prompt of each
  - secure the console, AUX and VTY lines with passwords and idle timeouts
  - explain why enable secret beats enable password and why type 7 encryption protects almost nothing
  - list the steps SSH needs on a Cisco router and spot a configuration that cannot work
sources:
  - {id: nu-ctbasntl, scope: "Week 8/Laboratory Activity 5.pdf (console cable to the RS-232 port; line console 0, line aux 0, line vty 0 4; password, login, exec-timeout, logging synchronous, transport input; saving the configuration); Week 10/Laboratory Activity 6.pdf (hostname; enable password vs enable secret; service password-encryption; show running-config); Week 10/Laboratory Activity 7.pdf (interface addressing and no shutdown; show ip interface brief; no ip domain-lookup; banner motd; hostname, domain name, RSA keys, local user, VTY transport ssh and login local; ip ssh version, timeout and retries)"}
verified: false
---
# Cisco IOS: console, AUX and VTY lines, passwords and SSH

Labs 5, 6 and 7 configure a Cisco 2901 router in Packet Tracer. Together they cover the first ten minutes of setting up any Cisco device: get a command line, lock the ways in, and turn on secure remote access.

## Getting in and the command modes

A new router has no IP address, so the first connection is the console port. Lab 5 uses Packet Tracer's light-blue console cable, from the PC's RS-232 port to the router's console port. The PC's Terminal program uses the default settings: 9600 baud, 8 data bits, no parity, 1 stop bit.

IOS has a ladder of modes. The prompt shows where you are:

```text
Router>               user EXEC: look, don't touch
  | enable
Router#               privileged EXEC: show everything, save, reload
  | configure terminal
Router(config)#       global configuration
  | line vty 0 4   /  interface g0/0
Router(config-line)#  Router(config-if)#   one line or interface
```

`exit` goes up one level. `end` (or Ctrl+Z) returns straight to privileged EXEC.

Changes take effect at once, in the running configuration in RAM. They are lost at reload unless saved to NVRAM with `copy running-config startup-config`. Lab 7 uses the older `write memory`, which does the same.

## The three kinds of line

A "line" is a way to reach the command line:

- **console (`line console 0`)**: the physical console port.
- **AUX (`line aux 0`)**: an auxiliary port, historically for a dial-up modem. Many newer models no longer have one.
- **VTY (`line vty 0 4`)**: virtual terminals for remote sessions over the network (Telnet or SSH). 0 4 means five lines, so five sessions at once.

Lab 5 sets the same commands on each line:

| command | effect |
|---|---|
| `password X` | sets the line password |
| `login` | asks for that password; without it the password is ignored |
| `exec-timeout 5 0` | logs out after 5 minutes 0 seconds idle |
| `logging synchronous` | reprints your half-typed command after a log message |
| `transport input ssh` | (VTY only) which protocols may connect |

`exec-timeout 0 0` means "never time out". That is handy in a lab and a bad idea anywhere else.

## Privileged mode: enable password vs enable secret

Lab 6 protects the step from `>` to `#`:

- `enable password X` stores X as plain text.
- `enable secret X` stores a hash of X. If both are set, the router uses the secret and ignores the password.

The lab says the secret is stored "in an encrypted format". It is hashed, which is better: a hash cannot be turned back into the password, only guessed. Older IOS uses salted MD5 (shown as type 5). Newer versions offer scrypt (type 9), which makes guessing much slower.

## service password-encryption and type 7

`service password-encryption` hides the plain-text passwords in the configuration: the line passwords, the enable password and local user passwords. They then appear as `password 7 <hex>`.

Type 7 is a fixed XOR with a 53-character key that has been public since the 1990s. The first two digits are an offset into the key; each following hex pair is one character XORed with the next key character. Anyone with the configuration file can reverse it in a second; exercise 2 does exactly that. Its only purpose is to stop someone reading a password over your shoulder.

So for privileged mode, always use `enable secret`. For SSH users, use `username X secret Y`, not `password`. Treat `service password-encryption` as cosmetic.

## Interfaces, lookups and banners (lab 7)

- `interface gigabitEthernet 0/0`, `ip address 192.168.1.1 255.255.255.0`, `no shutdown`. Router interfaces start shut down; switch ports start up.
- `show ip interface brief` lists each interface with its address and two states: Status (layer 1) and Protocol (layer 2). Both must say "up".
- `no ip domain-lookup`: when you mistype a command as one word, IOS treats it as a host name, tries to look it up in DNS and hangs for about 30 seconds. This turns the lookup off.
- `banner motd #...#`: the message of the day, shown before the login prompt. A warning such as "authorised access only" matters in some legal systems when prosecuting unauthorised access.

## SSH: every piece must be there

SSH needs five things on the router:

```text
1. hostname R1                       the key is named after host + domain
2. ip domain-name example.local
3. crypto key generate rsa           2048 bits; version 2 needs at least 768
4. username admin secret <pw>        a local user to log in as
5. line vty 0 4
     transport input ssh             SSH only, no Telnet
     login local                     check the local user list
```

Then `ip ssh version 2` refuses the old, broken version 1.

Two mismatches in the labs show how easy it is to get this wrong:

- **Lab 5** sets `transport input telnet ssh` with only a line password and `login`. With no RSA key and no user, SSH cannot work. Only Telnet gets in, and Telnet sends the password in clear text.
- **Lab 7** creates a local user with one name, but its explanation says the user is "admin" with privilege 15. Its test then logs in with `ssh -l admin`. That login fails, because no user called admin exists. The username you create must be the one you log in with. The command also sets no privilege level, so the user starts at level 1, not 15; `username X privilege 15 secret Y` would match the explanation.

Lab 7 also calls `ip ssh timeout 60` an idle timeout. It is the time allowed to finish logging in. The idle timeout is still `exec-timeout` on the VTY lines.

A note on the lab sheets: they ask students to use their own names and student numbers as passwords. That is fine for a graded exercise. For a real device it is a guessable password.

## Summary

- Modes: `>` user, `#` privileged, `(config)#` global, then line or interface modes. Save with `copy run start`.
- Console, AUX and VTY lines each need `password` plus `login` (or `login local`) and an `exec-timeout`.
- `enable secret` is a hash and overrides `enable password`. Type 7 encryption is reversible by anyone.
- SSH needs a hostname, a domain name, an RSA key, a local user and `login local` with `transport input ssh`.
