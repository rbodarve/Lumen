---
id: w55-05-privacy-gdpr-and-the-data-privacy-act
title: "Privacy: the GDPR and the Philippine Data Privacy Act compared"
week: 55
order: 5
minutes: 35
objectives:
  - explain why privacy is more than the confidentiality of personal data
  - compare the GDPR and the Data Privacy Act of 2012 on scope, principles, rights, breach notification and enforcement (the comparison the module promises but does not give)
  - tell aggregate information from information aggregation, and explain re-identification
  - apply data minimisation and pseudonymisation, and say why pseudonymised data is still personal data
sources:
  - {id: nu-ctinassl, scope: "Week 5/Module 2 Legal, Ethical, and Professiona Issues in Information Security.pdf, Lesson 1 privacy sections (privacy definition, customer information, aggregate information versus information aggregation, Privacy Act 1974, ECPA, HIPAA, Gramm-Leach-Bliley, identity theft and PII); Lesson 3 (privacy and PII, E.U. GDPR, PH Data Privacy Act of 2012, learning outcome comparing GDPR and DPA)"}
verified: false
---
# Privacy: the GDPR and the Philippine Data Privacy Act compared

## More than confidentiality

Module 2 defines privacy as protecting the confidentiality of personal data. That is the security professional's part of it, but privacy law asks more. A company can keep your data perfectly confidential and still violate your privacy: by collecting more than it needs, using it for a purpose you were never told about, keeping it forever, or refusing to show you what it holds. **Information privacy** is a person's control over how information about them is collected, used, shared and kept. Security is necessary for privacy; it is not sufficient.

**Personally identifiable information (PII)**, or **personal information** in Philippine law, is any information from which a person's identity is apparent or can reasonably be determined: name, address, ID numbers, account details, health data, and also combinations that point to one person.

## Aggregate information versus information aggregation

The module makes a distinction worth keeping:

- **Aggregate information** is "blinded" summary data: the number of calls per hour on a network, the average grade of a class. Individuals are not visible.
- **Information aggregation** combines facts about one person from many sources into a profile. Each fact may be harmless; together they identify and expose.

Aggregation is how "anonymous" data gets **re-identified**. Latanya Sweeney's well-known study (2000) estimated that ZIP code, birth date and sex alone single out about 87% of the U.S. population. Removing names is not anonymisation if the remaining fields can be joined with another data set.

## The comparison

The module's learning outcome asks you to describe the difference between the GDPR and the DPA, then describes each in one paragraph. Here is the comparison:

| | GDPR (EU) 2016/679 | Data Privacy Act, RA 10173 |
|---|---|---|
| In force | applies from 25 May 2018; replaced Directive 95/46/EC | enacted 2012; implementing rules 2016 |
| Regulator | a supervisory authority in each EU/EEA country | National Privacy Commission (NPC) |
| Who it binds | anyone processing personal data of people in the EEA, wherever the company is | anyone processing personal information in the Philippines, and, under conditions, outside it for Philippine citizens and residents |
| Core principles | lawfulness, fairness, transparency; purpose limitation; data minimisation; accuracy; storage limitation; integrity and confidentiality; accountability | transparency, legitimate purpose, proportionality |
| Legal basis | one of six bases (consent, contract, legal obligation, vital interests, public task, legitimate interests) | consent or another criterion listed in the Act; stricter conditions for sensitive personal information |
| Extra-protected data | "special categories" (health, religion, ethnicity, biometrics, sex life, and others) | "sensitive personal information", which also includes age, marital status, education and government-issued ID numbers |
| Rights of the person | information, access, rectification, erasure, restriction, portability, objection, not to be subject to purely automated decisions | to be informed, access, object, erasure or blocking, rectification, data portability, damages, to file a complaint |
| Breach notification | to the authority within 72 hours of becoming aware, if there is a risk to people | to the NPC and affected persons within 72 hours of knowledge, for breaches involving sensitive or financial information likely to cause serious harm (NPC Circular 16-03) |
| Data protection officer | required for public bodies and large-scale monitoring or sensitive processing | required for personal information controllers and processors |
| Penalties | administrative fines up to 20 million euros or 4% of worldwide annual turnover | criminal penalties (imprisonment and fines) per offence, plus NPC compliance orders |

The two laws share a family resemblance: both were shaped by the EU's 1995 directive. The practical differences: the GDPR enforces mainly through very large administrative fines, while the DPA relies on criminal penalties for listed offences and on NPC orders. The DPA's three principles compress the GDPR's list: **proportionality** covers data minimisation and storage limitation, **legitimate purpose** covers purpose limitation.

The U.S. has no single equivalent; it regulates by sector (HIPAA for health, Gramm-Leach-Bliley for finance, the Privacy Act of 1974 for federal agencies), as the module's U.S. section shows.

## What this means for the blog app

The CRUD app from the lab stores names, email addresses and passwords: personal information under the DPA. Applying the principles to your own code:

1. **Transparency**: a privacy notice saying what you collect and why.
2. **Legitimate purpose**: use the email for login and notifications, not for an unrelated mailing list.
3. **Proportionality**: do not collect birth dates or addresses you do not use; delete accounts and their data when users leave; keep logs only as long as needed.
4. **Security**: hashed passwords, access control and HTTPS (week 54, lesson 06) are what the DPA calls reasonable organisational, physical and technical measures.
5. **Breach readiness**: know who would notify the NPC, and how you would find out who was affected, before you need to.

**Pseudonymisation** replaces direct identifiers with tokens, for example a keyed hash of the student ID. It reduces risk, but whoever holds the key or a matching table can reverse the link, and the same person always gets the same token, so records can still be joined. Both laws therefore treat pseudonymised data as personal data. Only data that can no longer be linked to a person by reasonable means is anonymous. Exercise e2 shows the difference.

## Summary

- Privacy is control over collection, use, sharing and retention; confidentiality is one part.
- Aggregate statistics hide individuals; aggregating facts about one person exposes them, and enables re-identification.
- GDPR and DPA: similar principles and rights, 72-hour breach notification in both; GDPR enforces with large fines, the DPA with criminal penalties and the NPC.
- Pseudonymised data is still personal data; minimise what you collect in the first place.
