---
id: w55-01-what-information-security-protects
title: "What information security protects: C.I.A., the expanded list, and the parts of a system"
week: 55
order: 1
minutes: 35
objectives:
  - define confidentiality, integrity and availability and the four further characteristics in Module 1
  - tell a breach of possession from a breach of confidentiality, and integrity from authenticity
  - name the six components of an information system and a typical weakness of each
  - compare top-down and bottom-up security programmes, and say why security must stay usable
sources:
  - {id: nu-ctinassl, scope: "Week 5/Module 1 Introduction to Information Security.pdf, Lesson 1 (what is security, layers of security, C.I.A. triangle and critical characteristics of information, components of an information system, balancing security and access, bottom-up and top-down approaches, art, science and social science); Lesson 2 (business need, data and information, information asset, four functions); lesson summary and references"}
verified: false
---
# What information security protects: C.I.A., the expanded list, and the parts of a system

Module 1 opens the Information Assurance course. It follows the first chapter of Whitman and Mattord's *Principles of Information Security* closely; the module cites the 3rd edition, and the textbook has had several newer editions since. This lesson orders the definitions into a working vocabulary and adds the distinctions you need to apply them.

## The C.I.A. triangle

**Information security** protects information, and the systems that store, process and transmit it, from unauthorised access, use, disclosure, change or destruction. Three properties have been the core of the field since mainframe days:

- **Confidentiality**: only authorised people and systems can read the information. Broken by a leaked database, a sniffed password, or someone reading over your shoulder.
- **Integrity**: the information is whole and unchanged except by authorised changes. Broken by a tampered record, a corrupted file, or a bug that writes wrong values.
- **Availability**: authorised users can get the information when they need it, in a usable form. Broken by a denial-of-service attack, a power cut, or a ransomware encryption.

The three can conflict. The safest way to keep a file confidential is to lock it away, which harms availability. Most design decisions trade them against each other, and against cost and usability.

## The expanded list

Module 1 adds four characteristics, for seven in total. Use them when the triangle is too coarse to name what went wrong:

| Characteristic | Meaning | Example of a breach |
|---|---|---|
| Accuracy | the value is correct, as the user expects | a sensor reports in Fahrenheit, the dashboard assumes Celsius |
| Authenticity | it is genuine: what was originally created, by whom it claims | a forged email from "the dean" |
| Utility | it is useful for its purpose, in a usable format | a backup in a format no program can read any more |
| Possession | someone has control of the copy | a stolen laptop with an encrypted disk |

Two pairs are easy to confuse:

- **Possession versus confidentiality.** A thief who takes an encrypted laptop has possession but cannot read anything, so confidentiality holds. Every confidentiality breach is also a possession breach, but not the other way round.
- **Integrity versus authenticity.** A checksum (a hash such as SHA-256) shows that a file has not changed since the hash was computed: integrity. It does not show who made it, because an attacker who changes the file can compute a new hash. Authenticity needs a secret: a keyed hash (HMAC) or a digital signature. Exercise e2 shows the difference.

This list is close to Donn Parker's "Parkerian hexad" (confidentiality, possession, integrity, authenticity, availability, utility); the module adds accuracy.

## Six components of an information system

An **information system** is the whole set of hardware, software, data, people, procedures and networks an organisation uses to work with information. Each component needs its own protection:

```text
   people ---- procedures
     |              |
  software ---- data ---- hardware
                  |
               networks
```

- **Software** is the hardest to secure: programming errors cause a large share of attacks, and security is often added at the end of a project instead of designed in.
- **Hardware**: whoever can physically reach a machine can usually defeat its software controls (boot from a USB stick, remove the disk).
- **Data** is usually the attacker's target. Databases have access controls, but projects often do not use them. Paper printouts are data too.
- **People** make mistakes and can be deceived; they are a component, not just users of one.
- **Procedures** are written instructions. They leak information about how the system works, so share them on a need-to-know basis, and train people to follow them.
- **Networks** created most of the need for modern security: once machines connect to the internet, locks on doors are no longer enough.

Data and information differ: **data** are raw facts (a student's quiz scores); **information** is data organised to give meaning (the class average and its grade). An **information asset** is information with value to the organisation, plus the systems that handle it.

## Balance, and how programmes start

Security must allow reasonable access while it protects. A system so locked down that staff email files to their personal accounts to get work done is less secure, not more. Security staff and users share one goal: the right data available to the right people, with as little friction as possible.

A security programme can start in two ways:

- **Bottom-up**: system administrators improve the systems they run. They have the technical knowledge, but they lack authority, budget and staying power, so this rarely lasts.
- **Top-down**: senior management sets policy, goals, funding and accountability, usually with a named champion and a formal development life cycle. This approach succeeds more often.

The module finally calls security an art (no single manual covers a whole interconnected system), a science (faults have specific causes, and best practices reduce guesswork), and a social science (people inside and around the organisation decide most outcomes). All three views are useful; the third is the one technical students most often forget.

## Summary

- C.I.A.: confidentiality, integrity, availability, often in tension with each other and with usability.
- Expanded list: plus accuracy, authenticity, utility and possession.
- Possession can be lost while confidentiality holds; a plain hash gives integrity, not authenticity.
- Six components: software, hardware, data, people, procedures, networks; each has its own weaknesses.
- Top-down programmes with management support succeed more often than bottom-up efforts.
