---
id: w23-06-disk-scheduling-files-security
title: "Disk scheduling, file systems and OS security"
week: 23
order: 6
minutes: 40
objectives:
  - compute head movement for FCFS, SSTF, SCAN, LOOK, C-SCAN and C-LOOK
  - recognise when a worked "SCAN" example is really LOOK
  - name the file access methods and the common RAID levels
  - state the security goals and the difference between authentication and authorisation
sources:
  - {id: nu-ccopsysl, scope: "Week 11/Operating Systems.pdf (file systems, I/O systems, disk scheduling examples with head 50 and queue 30 40 10 60 20, RAID, concurrency, security)"}
  - {id: nu-ccopsysl, scope: "Week 7/Module_01.pdf (security and resource protection, authentication and authorisation)"}
verified: false
---
# Disk scheduling, file systems and OS security

The last OS lesson covers storage and protection. The Week 11 slides summarise the whole course and work four disk-scheduling examples, which we check here.

## Why disk scheduling matters

On a hard disk, the read/write head must move to the right cylinder before it can read. This **seek** is the slowest part of an access. When many requests are waiting, the order in which they are served changes the total head movement. (SSDs have no moving head, so these algorithms matter far less there.)

## The slides' example

The head is at cylinder **50**. The queue is **30, 40, 10, 60, 20**.

| algorithm | rule | service order | movement |
|---|---|---|---|
| FCFS | arrival order | 30, 40, 10, 60, 20 | 20 + 10 + 30 + 50 + 40 = **150** |
| SSTF | nearest request next | 60, 40, 30, 20, 10 | **60** |
| LOOK (slides: "SCAN") | sweep one way to the last request, then reverse | 60, then 40, 30, 20, 10 | 10 + 50 = **60** |
| C-LOOK (slides: "C-SCAN") | sweep up to the last request, jump to the lowest, sweep up again | 60, then 10, 20, 30, 40 | 10 + 50 (jump) + 30 = **90** |

All four totals match the slides. Two details deserve attention.

**SSTF ties.** From 50, cylinders 40 and 60 are both 10 away. The slides pick 60 and get 60. Picking 40 gives the order 40, 30, 20, 10, 60 and a total of **90**. A tie rule must be stated, or two correct students get different answers.

**SCAN versus LOOK.** The slides define SCAN correctly: the arm "moves to the end of the disk", then reverses. But their worked numbers turn around at 60, the last request, without going to the end. That is **LOOK**. The same holds for C-SCAN, which should run to the end of the disk and return to cylinder 0; turning at the last request is **C-LOOK**.

The slides give no disk size. On a disk with cylinders 0–199:

- SCAN (moving up): 50 → 199 → 10, a total of 149 + 189 = **338**;
- C-SCAN: 50 → 199, jump to 0, then up to 40: 149 + 199 + 40 = **388** if the return jump is counted. Textbooks differ on whether to count it, so say which convention you use.

The true SCAN and C-SCAN cost more here. In return they give more even waiting times, because every cylinder is passed at regular intervals. SSTF can starve requests at the far edges while new requests keep arriving near the head.

## File systems

- A **file** is a named collection of data. Types include text and binary.
- **Access methods:**
  - **sequential**: read in order, like a tape (log files, media streams);
  - **direct** (random): jump to any block by number (databases);
  - **indexed**: an index maps keys to blocks, then direct access follows (lookups by name or ID).
- **Directories** organise files in a hierarchy (a tree), with paths from the root.
- **Implementation:** the file system tracks which blocks belong to each file. Methods include contiguous, linked and indexed allocation (week 22 noted that linked allocation belongs here). It also tracks which blocks are free.

## RAID

RAID combines several disks for speed, safety or both:

| level | idea | survives |
|---|---|---|
| RAID 0 | **striping**: blocks spread across disks | no disk failure; fastest, no redundancy |
| RAID 1 | **mirroring**: identical copies | the loss of all but one copy |
| RAID 5 | striping with distributed **parity** | one disk failure |
| RAID 6 | two parity blocks per stripe | two disk failures |
| RAID 10 | mirrored pairs, then striped | one disk in each pair |

RAID is not a backup. Deleting a file or a ransomware attack is copied to every disk at once.

## Security

The goals are the **CIA triad**:

- **Confidentiality:** only authorised parties can read data.
- **Integrity:** data is changed only in authorised ways.
- **Availability:** systems and data are usable when needed.

Module 1 separates two checks that are often confused:

- **Authentication:** *who are you?* (password, biometrics, a security key)
- **Authorisation:** *what may you do?* (permissions, access-control lists)

Threats include malware, social engineering and software vulnerabilities. Defences start with the OS itself: the protected memory spaces and the user/kernel split from lesson 4. They continue with access control, encryption, firewalls and anti-malware.

> **Takeaway:** check a worked example against the definition it claims to follow. In this deck, SCAN and C-SCAN are really LOOK and C-LOOK.
