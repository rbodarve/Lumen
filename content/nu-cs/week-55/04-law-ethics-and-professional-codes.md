---
id: w55-04-law-ethics-and-professional-codes
title: "Law, ethics and professional codes: what binds a security professional"
week: 55
order: 4
minutes: 40
objectives:
  - distinguish law, ethics, policy, due care and due diligence, and list the five conditions that make a policy enforceable
  - name the Philippine laws a local security professional works under, which the module leaves out
  - correct four factual errors in the module's survey of laws (DMCA origin, SAFE Act, Personal Internet Safety 2007, RFC 1087)
  - explain why citing a source does not by itself make copying fair use
  - use the three conditions of deterrence to judge a proposed control
sources:
  - {id: nu-ctinassl, scope: "Week 5/Module 2 Legal, Ethical, and Professiona Issues in Information Security.pdf, Lesson 1 (law and ethics, liability, due care and due diligence, jurisdiction, policy versus law and the five criteria, types of law, U.S. laws: CFAA, PATRIOT Act, Computer Security Act, privacy, identity theft, export and espionage, copyright, SOX, FOIA; international: U.K., Australia, Council of Europe Convention on Cybercrime, WTO TRIPS, DMCA); Lesson 2 (ethics, cultural differences, education, deterring unethical behaviour, IAB RFC 1087, CEI, (ISC)2, ACM, SANS, ISACA); lesson summary"}
verified: false
---
# Law, ethics and professional codes: what binds a security professional

## The vocabulary

- **Laws** are rules a society enforces: they mandate or prohibit behaviour, with penalties. **Ethics** describe what a group considers acceptable; they rest on **cultural mores**, a group's fixed customs. Laws are usually drawn from ethics, but they do not cover everything that is unethical: reading a colleague's open screen may be legal and still wrong.
- **Liability** is the legal obligation to repair a wrong. An employer can be liable for an employee's act even if it never authorised it.
- **Due care**: the organisation takes the reasonable measures a prudent organisation would take. **Due diligence**: it keeps checking that those measures are actually in place and working. Due care is installing the backups; due diligence is testing the restore every quarter. Failing either increases liability.
- **Jurisdiction**: a court's authority over a person or organisation. Internet business creates exposure to courts far away ("long-arm" jurisdiction).

**Policy versus law.** Ignorance of the law is no excuse; ignorance of an organisation's policy can be. So a policy is enforceable only if the organisation can show five things:

1. **Dissemination**: the policy was made available to the employee.
2. **Review**: it was in a form the employee could read, including other languages or formats where needed.
3. **Comprehension**: the employee understood it (a short quiz is common evidence).
4. **Compliance**: the employee agreed to follow it, by signature or a click-through.
5. **Uniform enforcement**: it was enforced the same way for everyone, managers included.

Exercise e1 checks a policy's evidence against these five.

Types of law: **civil** law settles disputes between people and organisations; **criminal** law punishes conduct harmful to society and is prosecuted by the state. **Private** law (family, commercial, labour) and **public** law (criminal, administrative, constitutional) is a second, overlapping split.

## The laws you will actually work under

The module surveys U.S., U.K. and Australian laws; its source is a U.S. textbook. For a professional in the Philippines, the core laws are local. The module names only the Data Privacy Act, in its privacy section (lesson 05); the other three are not mentioned:

| Law | What it covers |
|---|---|
| RA 8792, Electronic Commerce Act (2000) | legal recognition of electronic documents and signatures; early hacking and piracy penalties |
| RA 8293, Intellectual Property Code (1997) | copyright, patents, trademarks, including software |
| RA 10173, Data Privacy Act (2012) | processing of personal information; the National Privacy Commission (lesson 05) |
| RA 10175, Cybercrime Prevention Act (2012) | illegal access, interception, data and system interference, misuse of devices, computer-related fraud and identity theft |

The Cybercrime Prevention Act is the local counterpart of the U.S. Computer Fraud and Abuse Act and the U.K. Computer Misuse Act: unauthorised access is an offence in itself, whatever the motive. Testing someone else's system without written permission, even "to help", falls under it. The Philippines has also acceded to the Council of Europe Convention on Cybercrime, which the module describes; that treaty exists to make cross-border investigation and extradition easier.

The U.S. laws remain useful as examples of categories: computer crime (CFAA), health data (HIPAA), financial data (Gramm-Leach-Bliley), financial reporting (Sarbanes-Oxley, where executives certify their figures and ask IT to vouch for the systems behind them), and trade secrets (Economic Espionage Act). Most U.S. federal computer laws protect federal systems; private organisations mostly answer to state laws, a point the module makes well.

## Four errors in the module's survey

1. **The DMCA's origin.** The module says the Digital Millennium Copyright Act (1998) was a response to EU Directive 95/46/EC. It was not. The DMCA implements the two 1996 WIPO treaties on copyright and on performances and phonograms. Directive 95/46/EC is the EU's 1995 data protection directive, the predecessor of the GDPR, and has nothing to do with copyright. The U.K. Database Right implements a different directive, 96/9/EC on databases.
2. **The SAFE Act.** The Security and Freedom through Encryption Act was a bill introduced several times in the late 1990s. It never became law, so it provides no protection.
3. **"Personal Internet Safety 2007".** This is listed as a U.K. law. It was a House of Lords committee report, not legislation.
4. **RFC 1087.** "Ethics and the Internet" was published in January 1989, not 1987, by what was then the Internet Activities Board; it was renamed the Internet Architecture Board in 1992. Most RFCs today come from the IETF, not the IAB.

Two further points are dated: Australia replaced its separate public and private privacy principles with the 13 Australian Privacy Principles in 2014, and the Convention on Cybercrime has many more parties than the 41 the module counts as of January 2014.

## Copyright: citing is not permission

The module says that if you acknowledge the author and cite the source, including portions of someone else's work is "entirely permissible". That is wrong, and it matters for every report you write. **Attribution** answers "who made this?"; it is required to avoid plagiarism. **Permission** answers "may I copy this?"; it comes from the owner, a licence, or a legal exception. U.S. fair use weighs four factors (purpose, nature of the work, amount used, effect on the market), and Philippine law has a similar fair-use provision in the Intellectual Property Code. A short quotation for commentary is usually fine; copying whole sections with a citation is not. The safe habit, which this course's lessons follow: write in your own words and cite the source by section.

## Ethics and professional codes

IT and security have no licensing body that can bar a member from practice, unlike medicine or law. Instead, associations keep codes of ethics for their members: ACM and ISSA (professional societies), (ISC)2 and ISACA (certification bodies; losing a certification is their sanction), SANS (training and GIAC certifications), the Computer Ethics Institute (its "Ten Commandments of Computer Ethics"), and the IAB's RFC 1087, which calls unauthorised access, disruption, waste, destroying integrity and compromising privacy unethical. The codes share core duties: avoid harm, protect confidentiality and privacy, respect intellectual property, be honest about your competence.

The module explains cultural differences with the claim that, to Western cultures, many Asian uses of software amount to piracy, because of traditions of collective ownership. Treat that as a dated generalisation, not a finding. Attitudes differ within every country, and the module's own next paragraph says education, not nationality, is the strongest factor.

## Why people break rules, and deterrence

The module names three causes and a control for each: **ignorance** (education, published policies), **accident** (careful planning and controls on privileged users), and **intent** (technical controls, then prosecution). Deterrence only works when three conditions hold together: **fear of the penalty**, a real **probability of being caught**, and a real **probability that the penalty is applied**. A severe penalty that is never enforced deters nobody. Exercise e2 puts numbers on this.

## Summary

- Law is enforced; ethics is expected; a policy binds only with dissemination, review, comprehension, compliance and uniform enforcement.
- Due care is doing the reasonable thing; due diligence is checking that it stays done.
- Philippine practice: RA 8792, RA 8293, RA 10173, RA 10175.
- The DMCA implements the 1996 WIPO treaties; the SAFE Act never passed; Personal Internet Safety 2007 is a report; RFC 1087 is from 1989.
- Citation prevents plagiarism; it does not grant permission to copy.
- Deterrence needs a feared penalty, a real chance of being caught, and a real chance of punishment.
