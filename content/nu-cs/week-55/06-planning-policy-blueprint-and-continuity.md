---
id: w55-06-planning-policy-blueprint-and-continuity
title: "Planning for security: policy, the blueprint, SETA and continuity"
week: 55
order: 6
minutes: 45
objectives:
  - order strategic, tactical and operational plans, and policy, standard and procedure, and write one of each for one goal
  - tell an EISP, an ISSP and a SysSP apart, and keep a policy maintainable (owner, review schedule, dates)
  - name the current ISO 27000 and NIST frameworks that replace the module's older references
  - explain defence in depth, why the perimeter model is giving way to zero trust, and what SETA adds
  - distinguish incident response, disaster recovery and business continuity, and use RTO and RPO in a business impact analysis
sources:
  - {id: nu-ctinassl, scope: "Week 5/Module 3 Planning for Security.pdf, Lesson 1 (strategic, tactical and operational planning; governance; policy, standards and practices; EISP, ISSP, SysSP, ACLs and configuration rules; policy management); Lesson 2 (blueprint and framework, ISO 27000 series, NIST documents, spheres of security, levels of controls, defence in depth, security perimeter); Lesson 3 (SETA: education, training, awareness); Lesson 4 (contingency planning, IR, DR and BC plans, CP team, business impact analysis per SP 800-34, incident planning, detection, reaction and containment, recovery and damage assessment, forensics, DR and BC planning, crisis management, consolidated plan, law enforcement); Week 5/filler activity on policy versus standard"}
verified: false
---
# Planning for security: policy, the blueprint, SETA and continuity

## From strategy to tasks

Module 3 starts with planning levels. Each level turns the one above into something more concrete:

```text
 strategic plan    (years)    "Protect customer data as we grow online sales"
        |
 tactical plans    (1-2 yrs)  "Roll out MFA for all staff by June; budget, staff, milestones"
        |
 operational plans (daily)    "Help desk enrols 20 accounts a day; weekly progress report"
```

**Governance** is senior management's job of setting direction, making sure objectives are met, overseeing risk and checking that resources are used responsibly. **Information security governance** applies the same to security. It sits with the board and executives, not the IT department, because only they can set priorities and budgets across the organisation (lesson 01's top-down approach).

## Policy, standard, procedure

The same chain applies to documents:

| Level | Says | Example |
|---|---|---|
| Policy | what and why; management's intent; rarely changes | "All company data must be protected against unauthorised access." |
| Standard | what exactly, measurably; mandatory like the policy | "Accounts use passwords of at least 15 characters, checked against a breach list, plus MFA." |
| Procedure / practice / guideline | how, step by step | "To enrol MFA: open the portal, scan the code, store the recovery codes." |

A good example sits in this week's filler activity on policy versus standard. It gets the hierarchy right: a broad policy, then a concrete standard. But its sample standard requires passwords to be changed every week. After lesson 03 you can see the problem: forced periodic changes produce predictable passwords, and current NIST guidance says to change a password only on evidence of compromise. A standard is only as good as the evidence behind it, so standards need review as guidance changes.

Three kinds of policy:

- **Enterprise information security policy (EISP)**: one executive document that sets the purpose, scope and responsibilities of the whole security programme and the penalties for violations.
- **Issue-specific policy (ISSP)**: one topic each, updated often: email, internet use, BYOD, removable media, unapproved cloud storage. It can be kept as separate documents, one comprehensive document, or a modular set.
- **Systems-specific policy (SysSP)**: how one system is configured and operated. It mixes managerial guidance with technical specifications: **access control lists** (who may do what to which resource) and **configuration rules** (how a system such as a firewall reacts to traffic).

A policy stays useful only with **an owner** (the policy administrator), **a review schedule**, **a way to suggest changes** (anonymous if the topic is sensitive), and **dates of origin and revision** on the document. Undated policies cause the confusion the module warns about: nobody knows which version applies. Exercise e2 checks a policy list for these.

## The blueprint and current frameworks

The **framework** is the overall approach; the **blueprint** is the detailed plan built from it: which controls, in which order, by whom. The module's two families of frameworks are still the main ones, but its versions are old:

- **ISO/IEC 27000 series**. The module traces BS 7799 to ISO 17799 (2000) to ISO 27002 (2007). Today, **ISO/IEC 27001:2022** defines the management system an organisation can be certified against, and **ISO/IEC 27002:2022** describes 93 controls in four themes: organisational, people, physical and technological. ISO standards are sold, not free.
- **NIST**. The NIST documents are free, which the module rightly notes. Current key documents are the **Cybersecurity Framework (CSF) 2.0** (2024), with six functions, Govern, Identify, Protect, Detect, Respond, Recover; **SP 800-53** (control catalogue); **SP 800-30** (risk assessment); **SP 800-34** (contingency planning, which the module uses for its BIA); and **SP 800-61** (incident response). Several items on the module's list are old revisions (it cites SP 800-37 Rev. 1; Rev. 2 appeared in 2018), and the FASP site it recommends no longer exists.

Inside the blueprint:

- **Levels of control**: **managerial** (policy, risk management, planning), **operational** (personnel and physical security, backups, incident handling), **technical** (access control, encryption, firewalls).
- **Defence in depth**: several independent layers, so one failure is not a breach. For the blog app: a firewall, then HTTPS, then server-side authorisation, then hashed passwords, then backups.
- **Security perimeter**: where the organisation's protection ends and the outside begins. The module notes that a perimeter does nothing against insiders. Cloud services and remote work weakened it further, which is why many organisations now adopt **zero trust**: no request is trusted because of where it comes from; every request is authenticated and authorised (NIST SP 800-207).

## SETA

Employees' mistakes are among the top threats (lesson 02), so the module's **security education, training and awareness (SETA)** programme is a control, run by the CISO:

- **Education**: deep, formal knowledge for those who design and run security (degrees, certifications).
- **Training**: hands-on skills for doing one's own job securely (how to handle customer data at the counter).
- **Awareness**: keeping security in everyone's mind: newsletters, posters, short videos, phishing simulations. The module calls it one of the least frequently implemented and most beneficial programmes.

## Contingency planning

Contingency planning has three plans, used as an event grows:

```text
 event detected -> incident response plan (IR): contain, eradicate, recover
                     | damage is major or the site is lost
                     v
                  disaster recovery plan (DR): restore systems at the primary site
                     | primary site unusable for a while
                     v
                  business continuity plan (BC): run critical functions at an alternate site
 (crisis management runs alongside: people first, communication to staff, customers, regulators, media)
```

The team that writes them needs a **champion** (a senior manager), a **project manager**, and members from business, IT and security.

**Business impact analysis (BIA)** comes first. Following NIST SP 800-34, it identifies the critical business processes, the resources they need, and the recovery priorities. Two numbers make the priorities concrete; the module does not name them, but every BIA uses them:

- **Recovery time objective (RTO)**: how long a process can be down before the harm is unacceptable.
- **Recovery point objective (RPO)**: how much recent data you can afford to lose, which sets how often you back up. An RPO of 1 hour with nightly backups is a gap.

Exercise e1 orders recovery by RTO and flags RPO gaps.

**Incident response.** The module uses four phases: planning, detection, reaction, recovery. NIST SP 800-61 (Rev. 2) names them preparation; detection and analysis; containment, eradication and recovery; post-incident activity. Its 2025 revision maps incident response onto the CSF functions instead. One slip in the module: it says reaction "take[s] place as soon as the incident is over", but containment is about stopping an incident that is still happening. Containment options grow in cost: disable a compromised account, block traffic at the firewall, stop a service, take a server offline, and only as a last resort shut everything down. Recovery then fixes the vulnerability, repairs failed safeguards, improves monitoring, restores data and services, and keeps watching.

**Evidence.** If an incident may become a crime or a lawsuit, collect evidence by forensic rules: preserve originals, work on copies, and record who handled what and when (the chain of custody). Untrained staff can destroy evidence. The module advises getting to know law enforcement before you need them; in the Philippines that means the PNP Anti-Cybercrime Group and the NBI Cybercrime Division, plus the National Privacy Commission when personal data is involved (lesson 05).

Plans must be **tested**: at least a walk-through (talk-through) where the team reads the plan aloud against a scenario, better a simulation. Keep a copy where it can be reached when the main systems are down.

## Summary

- Strategic, then tactical, then operational plans; policy, then standard, then procedure.
- EISP for the whole programme, ISSPs per issue, SysSPs per system; each policy needs an owner, reviews and dates.
- Current frameworks: ISO/IEC 27001 and 27002:2022, NIST CSF 2.0 and the SP 800 series.
- Defence in depth; perimeters fail against insiders, so zero trust checks every request.
- SETA: education, training, awareness.
- IR, then DR, then BC; the BIA sets priorities with RTO and RPO; test the plans.
