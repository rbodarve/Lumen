---
id: w55-02-threats-vulnerabilities-and-attacks
title: "Threats, vulnerabilities and attacks: the vocabulary and the twelve categories"
week: 55
order: 2
minutes: 35
objectives:
  - use threat, threat agent, vulnerability, exploit, attack and control precisely in one sentence about an incident
  - place an incident in one of the twelve threat categories, including the theft category Module 1 lists but never describes
  - correct three dated or self-contradictory claims in the module (hackers "for no criminal reason", DDoS has no defence, the missing social engineering section)
  - build a simple threat register and find assets without controls
sources:
  - {id: nu-ctinassl, scope: "Week 5/Module 1 Introduction to Information Security.pdf, Lesson 3 (cybercrime and types of cybercriminals; threats versus attacks, threat agent, exploit, vulnerability; threat categories: intellectual property, quality of service, espionage or trespass with hacker types, forces of nature, human error, extortion, sabotage, software attacks, hardware and software failures, obsolescence); lesson summary list of twelve categories"}
verified: false
---
# Threats, vulnerabilities and attacks: the vocabulary and the twelve categories

## Six words, one sentence

Module 1 defines the terms in a paragraph. Keep them apart by fitting them into one sentence:

> A **threat agent** uses an **exploit** against a **vulnerability** in an asset where no effective **control** exists; the act is an **attack**, and the possibility of it was the **threat**.

- **Threat**: a category of object, person or event that could harm an asset. Threats are always present: the threat of a thunderstorm exists all summer.
- **Threat agent**: the specific instance of a threat: this hacker, this storm, this careless employee.
- **Vulnerability**: a weakness in the asset or its defences: an unpatched server, a weak password, a door without a lock.
- **Exploit**: the technique or tool that takes advantage of a vulnerability. Also a verb.
- **Attack**: the act that may cause a loss. It exists only while it happens: the storm overhead, not the forecast.
- **Control** (also safeguard or countermeasure): a measure that reduces the vulnerability or the damage.

Worked example. The blog from week 54, lesson 06, lets anyone register as admin. The vulnerability is the register route trusting the `role` field. The exploit is a crafted request with `"role": "admin"`. A student who sends it is the threat agent, sending it is the attack, and the control that was missing is a server-side allowlist.

## The twelve categories

The module's summary lists twelve categories of threat. Its body describes eleven: **theft** has no section of its own. Theft is the illegal taking of property, physical (a laptop) or electronic (a copied customer database). Electronic theft is hard to notice, because the original stays where it was; this is the possession characteristic from lesson 01.

| Category | Example | Mainly harms |
|---|---|---|
| Compromises to intellectual property | pirated software, copied course videos | possession, legal standing |
| Deviations in quality of service | ISP outage, power cut, cloud provider down | availability |
| Espionage or trespass | shoulder surfing, unauthorised login | confidentiality |
| Forces of nature | flood, fire, earthquake, typhoon | availability |
| Human error or failure | an email to the wrong list, a deleted table | all three |
| Information extortion | ransomware that also threatens to publish | availability, confidentiality |
| Sabotage or vandalism | website defacement, deleted files by a leaver | integrity, reputation |
| Software attacks | malware, denial of service | all three |
| Technical hardware failures | disk failure, faulty memory | availability, integrity |
| Technical software failures | bugs, trap doors left by programmers | all three |
| Technological obsolescence | unsupported operating system without patches | all three |
| Theft | stolen laptop, copied database | possession, confidentiality |

Categories overlap. Ransomware is a software attack used for extortion; a leaver who deletes files is sabotage by an insider. The categories are a checklist that keeps you from forgetting a whole class of threats, not a set of boxes with sharp edges. **Forces of nature** cannot be prevented, only prepared for: backups in another location, disaster recovery and business continuity plans.

Two details worth keeping:

- **Competitive intelligence vs industrial espionage**: gathering information legally (reading a rival's public website) versus crossing a legal or ethical line (bribing their staff).
- **Professional hacker vs penetration tester**: they may use the same tools. The tester has written authorisation and delivers a report; the difference is authorisation and ethics, not skill.

## Three claims to correct

1. **"Hackers often hack for no criminal reason."** The module's list of cybercriminal types includes this line, which contradicts itself: unauthorised access is itself a crime under most computer-misuse laws, including the Philippine Cybercrime Prevention Act of 2012 (RA 10175). The older distinction is by intent: white hat (authorised), grey hat (unauthorised but without intent to harm, still illegal), black hat (malicious).
2. **"There are no controls that any single organization can apply against DDoS."** That was the textbook's view in an earlier era. Today an organisation can buy DDoS protection from its ISP or a content delivery network, which absorbs traffic at many locations before it reaches the server, and can add rate limiting and autoscaling. A small site cannot stop a large attack on its own, but it is not defenceless.
3. **"Social engineering is discussed in detail in Human Error or Failure."** It is not: that section has no social engineering content. The cross-reference was carried over from the textbook, where the section is longer. Social engineering means manipulating people into breaking procedure: phishing, pretexting (posing as IT support), baiting (an infected USB stick left in the car park). Lesson 03 covers it with the password attacks.

## A threat register

A **threat register** lists, for each asset, the threats and vulnerabilities that apply and the control in place. It turns the categories into work: every row without an effective control is an exposure to fix or to accept on purpose. Exercise e1 builds the core of one; e2 checks which categories a register forgot. Module 3 (lesson 06 this week) adds likelihood and impact to rank the rows.

## Summary

- A threat is the possibility; an attack is the act; a vulnerability is the weakness; an exploit uses it; a control reduces it.
- Twelve threat categories; theft is listed but never described in the module.
- Categories overlap; use them as a checklist.
- Hacking without authorisation is a crime whatever the motive; DDoS protection services exist; the social engineering cross-reference points nowhere.
- A threat register shows which assets lack controls.
