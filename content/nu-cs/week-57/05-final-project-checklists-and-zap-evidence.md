---
id: w57-05-final-project-checklists-and-zap-evidence
title: "Final project review, part 2: checklists, headers and proof from a rescan"
week: 57
order: 5
minutes: 40
objectives:
  - separate secure coding practices (code) from server hardening (configuration), and fill each checklist with the right items
  - read the common ZAP header alerts and set the matching headers in Express, including where the headers must be sent
  - record a false positive honestly instead of marking it implemented
  - prove a fix with evidence (header output, config excerpt, before-and-after alert counts) instead of a status column
sources:
  - {id: nu-ctinassl, scope: "Week 13/Documentation_OldStoreCollection_Final.pdf (Chapter 4 secure coding checklist; Chapter 5 server hardening checklist; Chapter 6.1 initial ZAP report with 13 alerts; Chapter 6.2 post report); Week 13/Course Project Specification (secure coding, server hardening and vulnerability assessment requirements)"}
verified: false
---
# Final project review, part 2: checklists, headers and proof from a rescan

Chapters 4 to 6 of the Old Store Collection document hold the scored work: secure coding, server hardening and the two ZAP reports. Every row in all three tables says "Implemented". This lesson asks what a reader can verify.

## 1. The two checklists are one list, twice

Put the two tables side by side:

| Chapter 4: secure coding (12 rows) | Chapter 5: server hardening (12 rows) |
|---|---|
| CSP configured, CSP header enabled | CSP directives fully defined, security headers configured |
| Restricted CORS policy | CORS policy restricted |
| HTTPS enforced, HSTS enabled | HTTPS / SSL enforced, HSTS enabled |
| Clickjacking protection | Clickjacking protection |
| X-Powered-By removed | X-Powered-By disabled |
| MIME sniffing disabled | MIME sniffing protection |
| Cache control (two rows) | Cache control |
| Sensitive comments removed | Sensitive comments removed |
| Timestamp exposure reviewed | Timestamp disclosure reviewed |
| (none) | Server error messages minimized |

Eleven of the twelve hardening rows repeat a secure coding row. All of them come from the ZAP alert list. In Chapter 4 the "Derived From" column is sometimes circular: "CSP header enabled" is derived from "CSP header enabled".

The two checklists should cover different layers:

```text
 Secure coding (code you write)          Server hardening (how you run it)
 -------------------------------         ----------------------------------
 input validation on every route         security headers (Helmet)
 output encoding, no raw HTML            HTTPS and HSTS in production
 parameterised queries, no $ operators   CORS allow-list
   from user input (NoSQL injection)     no X-Powered-By, no stack traces
 password hashing (bcrypt or scrypt)     rate limiting on login
 authorisation and ownership checks      secrets outside the repo
 central error handler                   least-privilege database user
 no secrets in source                    npm audit, pinned versions
```

Headers are configuration, so they belong on the right. The left column is where the serious MERN flaws live: role taken from the request, missing ownership checks, plain-text passwords (week 54, lesson 06). None of the left-column items appear in either checklist. The prose in section 3.3 claims hashing and role-based access, but no code shows them.

## 2. The header alerts, and one fix that covers most of them

Eight of the thirteen initial alerts are about missing or leaking headers (CSP twice, CORS, clickjacking, X-Powered-By, HSTS, nosniff, cache control). In Express, the Helmet middleware sets most of them in one call:

```js
const helmet = require("helmet");
app.disable("x-powered-by");            // Helmet also removes it
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      imgSrc: ["'self'", "https://covers.openlibrary.org"],
      frameAncestors: ["'none'"],        // clickjacking, replaces X-Frame-Options
      formAction: ["'self'"],            // has no default-src fallback
    },
  },
}));
```

Three details decide whether the rescan passes:

1. **Where the page is served.** ZAP reports headers on the responses it fetched. If ZAP scanned the React pages, the headers must come from whatever serves those pages. In development that is the React dev server, in production it is the static host. Helmet on the API only covers API responses. The document does not say which URL was scanned.
2. **No-fallback directives.** "CSP: Failure to Define Directive with No Fallback" means that `frame-ancestors` and `form-action` do not inherit from `default-src`. They must be set explicitly.
3. **HTTPS on a laptop.** "HTTP Only Site" cannot be fixed by a header. It needs a TLS certificate (for local work, a tool such as mkcert) or a deployed host. HSTS is only honoured over HTTPS. Sent from localhost, it can make the browser refuse plain HTTP on that host for months. The document marks HTTPS as implemented but never says how.

## 3. A false positive is a result, not a failure

"Timestamp Disclosure - Unix" fires when ZAP sees a ten-digit number that could be a date. In a React bundle this is usually a build hash or a library constant. The correct row says:

| Alert | Decision | Reason |
|---|---|---|
| Timestamp Disclosure - Unix | False positive, accepted | value is a build constant in the JS bundle, not server data |
| Modern Web Application | Informational, no action | describes the app type |

The document writes "Implemented" for "Timestamp exposure reviewed". Reviewing is fine, but nothing was implemented, and the reader cannot tell what the review found. Writing the decision and the reason is more honest, and graders reward it.

## 4. The post report needs ZAP output

Section 6.2 is a table of twelve risk areas with "Implemented" next to each. It contains no output from a second scan. The video script goes further: it says the post-assessment "showed" that all medium and low alerts were gone. That may be true, but the document gives no evidence.

A post report that proves the claim has three parts:

1. **Alert counts by risk, before and after.**

   | Risk | Initial | Post |
   |---|---|---|
   | Medium | 5 | ? |
   | Low | 4 | ? |
   | Informational | 4 | ? |

2. **A three-way diff.** List each alert as fixed, still open or new. New alerts are common: adding a CSP often triggers "CSP: Wildcard Directive" or "style-src unsafe-inline".
3. **Proof per fix.** One header dump (for example from `curl -I` or the browser's Network tab) shows CSP, HSTS, nosniff and the missing X-Powered-By in a single screenshot.

The rubric's vulnerability assessment row scores the comparison of the two scans. A status column cannot earn that row; a diff can.

## 5. A checklist row that earns points

```text
 ID   Practice               Threat   Evidence                          Status
 ---  ---------------------  -------  --------------------------------  ----------------
 S3   ownership check on      T2      routes/reviews.js lines 40-52,     Implemented,
      review delete                   test: other user gets 403          tested
 H5   CSP with                ZAP-1   curl -I output, fig. 6.3           Implemented,
      frame-ancestors none    ZAP-5                                      rescan clean
 H9   timestamp alert         ZAP-8   bundle constant, see 6.1 note      False positive
```

Each row links a threat ID, points to evidence a reader can check, and gives a status that means something.
