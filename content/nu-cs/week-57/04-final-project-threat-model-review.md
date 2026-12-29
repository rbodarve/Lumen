---
id: w57-04-final-project-threat-model-review
title: "Final project review, part 1: the threat model of a MERN bookshop"
week: 57
order: 4
minutes: 40
objectives:
  - map each chapter of a final project document to the seven required sections and the five rubric rows
  - tell a STRIDE threat model from a DREAD-scored list of scanner alerts, and say what each can and cannot find
  - draw a data flow diagram of the system that exists, with trust boundaries that data flows actually cross
  - add the application-level threats a passive scanner never reports (role escalation, ownership checks, token handling)
sources:
  - {id: nu-ctinassl, scope: "Week 13/Documentation_OldStoreCollection_Final.pdf (Chapter 1 description and purpose; Chapter 2 screens 2.1-2.16; Chapter 3 threat model design table, architecture figure, trust boundary figure, threats identified figure with DREAD columns, mitigation plan table); Week 13/Course Project Specification (required sections, rubric rows)"}
verified: false
---
# Final project review, part 1: the threat model of a MERN bookshop

The final project for this course is a web application plus a document with seven required sections (week 56, lesson 03). This lesson and the next one review one finished example: Old Store Collection, a solo MERN project that sells rare and antique books. The document is 17 pages long. The review is not about the grade. It asks a narrower question: does each claim in the document rest on evidence?

## 1. How the chapters map to the specification

```text
 Spec section                         Document chapter            Rubric row it feeds
 ----------------------------------   -------------------------   -------------------------------
 Web application description          Ch 1 (1.1, 1.2)             Presentation
 Screen designs                       Ch 2 (2.1 - 2.16)           Presentation
 Threat model                         Ch 3 (3.1 - 3.3)            (no row: link it by threat IDs)
 Secure coding checklist              Ch 4                        Secure coding
 Server hardening checklist           Ch 5                        (no row: link it by threat IDs)
 ZAP initial and post reports         Ch 6 (6.1, 6.2)             Vulnerability assessment
 Reflections                          Ch 7                        Communication
```

All seven sections are present, and the table of contents matches the chapters. Chapter 2 is good practice: each of the 16 screens has a screenshot and two or three sentences, and the screens are grouped by role (visitor, logged-in user, manager, admin). Chapter 7 is the strongest prose in the document. It names the key lesson: findings such as missing security headers and loose CORS came from overlooked configuration, not from broken features.

## 2. What Chapter 3 actually contains

Chapter 3 has four parts:

1. A business-case table (industry, requirements, assets, team "Solo", objective).
2. An architecture figure: User, Browser, HTTPS/CDN, Web Frontend, Backend Platform, Database, Payment Gateway, Shipping/Fulfillment.
3. A trust-boundary figure with three dashed labels: Trust Boundary, App Boundary, Admin Boundary.
4. A "threats identified" figure that scores 11 ZAP alerts, and a mitigation table that lists all 13. The figure drops two informational alerts ("Modern Web Application" and "Retrieved from Cache") and merges the cache findings into one row.

Section 3.2 says the threats were found "using ZAP" and "following STRIDE". The figure, however, has no STRIDE column. Its columns are D, R, E, A, D: a DREAD score for each ZAP alert. All 11 averages are correct (for example HTTP-only site: (9+9+8+9+9)/5 = 8.8, rated High).

So the arithmetic is right, but the method is mislabelled. Compare the two:

| | STRIDE threat model | DREAD-scored scanner alerts |
|---|---|---|
| Starting point | the data flow diagram, element by element | the scanner's output |
| Question asked | what could go wrong at this element? | how bad is this alert? |
| Finds | design flaws, logic flaws, missing controls | what the scanner can observe from outside |
| Typical result for a MERN app | "a user can register as admin", "user A can delete user B's review" | "CSP header not set", "X-Powered-By leaks" |

A passive scan sees HTTP responses. It cannot see that the register route trusts a `role` field, or that the review-delete route never compares the review's author with the caller. Those were the most serious flaws in the course's own Guide 4 blog (week 56, lessons 01 and 02). A threat model that starts from ZAP inherits ZAP's blind spots.

## 3. The diagrams describe a different system

Chapter 2 says checkout is "not yet functioning". The architecture figure still shows a Payment Gateway, a Shipping/Fulfillment service, a CDN and a backend box with "Pricing & MOQ" (minimum order quantity), which no screen uses. The text of 3.1 also speaks of "order management" and "purchase transactions".

This is a common mistake: a diagram copied from a template or an example, then not trimmed. The rule is simple: model the system that exists, and list planned parts separately as future scope. Otherwise the threat model spends effort on a payment flow that does not exist and misses the flows that do.

The trust-boundary figure has a second problem. A trust boundary is a line that data crosses when it moves between parts with different trust (week 56, lesson 05). In the figure, the boundaries are labels under boxes. No arrow visibly crosses them, and the database has no boundary at all.

A corrected diagram for the system as built:

```text
   untrusted                    |  server (trusted)                    |  data store
                                |                                      |
  [Visitor] --GET books-------->|                                      |
  [Customer] --login/JWT------->| (Express API) --queries------------> | (MongoDB)
  [Customer] --review, cart---->|   - auth middleware                  |
  [Manager] --article, post---->|   - role checks                      |
  [Admin] --books, users------->|                                      |
                                |                                      |
             browser <-> API boundary              API <-> database boundary
```

Every arrow that crosses a vertical line is a place to ask the six STRIDE questions.

## 4. Threats the document should list

Applying STRIDE to the flows above gives threats like these. The document's mitigation prose (3.3) claims controls for several of them: role-based access, password hashing, logging. But no table, screenshot or code excerpt shows them.

| ID | Element | STRIDE | Threat | Evidence to show |
|---|---|---|---|---|
| T1 | register flow | Elevation | client sends `role: "admin"` | handler code that ignores `role` |
| T2 | review/comment delete | Tampering | user deletes another user's review | ownership check in the route |
| T3 | login flow | Spoofing | password guessing | rate limiter config, failed-login log |
| T4 | JWT | Spoofing | weak or committed signing secret | secret length, secrets file in .gitignore |
| T5 | admin actions | Repudiation | admin deletes a book, no record | audit log line |
| T6 | API errors | Information disclosure | stack traces in responses | error handler code |
| T7 | book list | Denial of service | unbounded queries | pagination limit |

Then the ZAP alerts join the table as extra rows, each linked to a threat ID. That link is what makes the threat model count toward the scored rows, since it has no rubric row of its own.

## 5. What to keep

- Screens grouped by role, each with a screenshot.
- DREAD averages that are arithmetically correct, with the scale stated.
- A mitigation table with one fix per alert.
- A reflection that draws a real lesson.

One detail to fix in any copy: the threat figure is a screenshot of a text editor showing a Markdown table, with literal asterisks and the desktop taskbar visible. Paste the table as a real table instead. It is easier to read and easier to grade.
