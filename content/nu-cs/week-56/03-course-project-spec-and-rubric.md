---
id: w56-03-course-project-spec-and-rubric
title: "The security course project: what to build, what to document, and how it is scored"
week: 56
order: 3
minutes: 30
objectives:
  - map each of the seven documentation sections to the rubric component that scores it
  - notice which required work (threat model, server hardening) the rubric does not name, and how to make it count anyway
  - plan a before-and-after OWASP ZAP assessment that shows remediation, not just a list of alerts
  - turn rubric descriptors into a checklist you can verify before submitting
sources:
  - {id: nu-ctinassl, scope: "Week 9/CTINASSL AY 2025-2026 Course Project Specification and Rubrics.pdf (project requirement: SME web application with secure coding and server hardening; documentation sections 1-7; video presentation; course project rubrics with five components scored 0-4 and bands; peer and self evaluation rubric); Week 6/Reference_CTINASSL_FinalOutputFormat.pdf; Week 6/Proof_OTE_Midterm_2025-12-12.pdf (proof of the online term exam, no content)"}
verified: false
---
# The security course project: what to build, what to document, and how it is scored

## The brief

Each team builds a web application for a small or medium business (e-commerce, inventory, an information system, or a capstone-related system), applies secure coding practices, and hardens the web server it runs on. This is the CRUD app from Self-Paced Activity 1 (week 54, lesson 05) taken to the end: assessed, threat-modelled, fixed, hardened and assessed again. The deliverables are a printed and soft-copy document and a video walkthrough.

The documentation has seven sections:

1. **Introduction**: what the system does and for whom.
2. **Screen designs**: every screen, labelled, with its purpose.
3. **Threat model**: the design, the threats found and the mitigation plan (Self-Paced Activity 3, lesson 05).
4. **Secure coding checklist**: which practices you implemented (Activity 4, lesson 06).
5. **Server hardening checklist**: which hardening techniques you applied to the server (Activity 5, lesson 06).
6. **OWASP ZAP report summary**: the initial and the post-remediation scans (Activity 2, lesson 04).
7. **Individual reflection**: what you learned about secure coding and its business implications.

The video covers the same ground and must show the app, the initial scan, the threat model, the secure coding and hardening work as a live walkthrough, and the final scan.

## The rubric

Five components, each scored 0 (unsatisfactory) to 4 (exceptional), for a total of 20. The bands are Exceptional 20, Proficient 16-19, Satisfactory 12-15, Needs Improvement 8-11, Unsatisfactory 0-7. Note how steep the top is: one component at 3 instead of 4 already drops a team from Exceptional to Proficient.

| Component | What a 4 requires | Fed by sections |
|---|---|---|
| Secure coding practices implementation | no remaining vulnerabilities; comprehensive input validation, error handling and secure data storage; effective use of standards such as OWASP and SANS | 4, 6 |
| Secure web application development | fully functional and secure app; robust authentication and authorisation; encryption in transit and at rest | 1, 2, 6 |
| Security testing and vulnerability assessment | penetration testing plus static and dynamic analysis; all critical vulnerabilities found and fixed; a detailed report with mitigations; automated tools and manual testing | 3, 6 |
| Documentation | comprehensive, well organised, covering all aspects | all |
| Presentation | clear, concise, professional; effective visuals and demonstrations; excellent communication | video |

The first three components map to one student outcome (SO2) and the last two to another (SO5). The peer and self evaluation is a separate 20-point sheet: contribution, communication, meeting deadlines, quality of work and collaboration.

## What the rubric does not name

Two required sections have no rubric row of their own:

- **Server hardening** (section 5) appears in no descriptor. It can only earn credit through "documentation covering all aspects" and, indirectly, through "encryption in transit" (HTTPS is a hardening step).
- **The threat model** (section 3) is not named either; it fits best under security testing, as the reason for your manual tests.

Do not read this as "optional". Make the connection explicit for the grader: in the threat model, give each threat an ID (for example T-03, "self-registration as admin"); in the hardening and coding checklists, cite the threat IDs each item mitigates; in the ZAP summary, show which alerts disappeared. A grader can then see that one piece of work earns credit in three rows.

The rubric also mixes scales: "secure coding" asks for **no** vulnerabilities, while "security testing" asks for remediation of all **critical** ones. Real assessments always leave some low-risk findings. Say which remaining alerts you accept and why (for example, an informational ZAP alert about a modern browser header that does not apply). An explained, accepted risk reads as professional; an unexplained alert reads as missed.

## Before and after, not just a list

The strongest evidence in this project is the difference between two scans of the same app:

```text
 initial ZAP scan --> threat model --> fixes (code + server) --> post ZAP scan
        |                                                              |
        +----------------- compare by alert and risk -----------------+
           fixed / still open (accepted?) / new since the fixes
```

Run both scans with the same scope, the same ZAP version and the same login (an authenticated scan finds far more than an anonymous one). Report counts by risk level (High, Medium, Low, Informational), then list each fixed alert with the change that fixed it. Watch for **new** alerts after the fixes: adding a feature or a library can introduce issues, and a report that shows you noticed is worth more than one that hides them. Exercise e2 does this comparison.

## A pre-submission checklist from the descriptors

Turn every "Exceptional" descriptor into a yes/no question you can prove with a screenshot or a file:

- Every input validated on the server (not only in the form)? Every error handled without leaking stack traces?
- Passwords hashed with a slow salted algorithm? Secrets out of the repository?
- Authorisation checked on the server for every protected route, including edit and delete?
- HTTPS everywhere? Data at rest encrypted where the business needs it (backups, sensitive fields)?
- Automated scan (ZAP) and manual tests both documented? Static analysis (for example `npm audit` and a linter with security rules) run?
- Each fix linked to a threat ID and a ZAP alert?

The reference final-output screenshots show where the Guide 4 app starts: plaintext passwords on the admin dashboard and several self-registered admin accounts. Every row of that table is a finding for your initial report.

## Summary

- Seven documentation sections plus a video; five rubric components at 0-4, total 20.
- One component below 4 drops a team from Exceptional; plan to evidence each descriptor.
- Server hardening and the threat model have no rubric row; link them to the scored rows with threat IDs.
- Compare an initial and a post ZAP scan with the same scope; report fixed, accepted and new alerts.
