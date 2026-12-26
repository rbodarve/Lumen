---
id: w57-06-final-video-revised-activity-5-and-course-wrap-up
title: "The project video, the MERN version of Activity 5, and the course in one map"
week: 57
order: 6
minutes: 35
objectives:
  - check a video script against the specification's required segments and add the walkthroughs it asks for
  - write a two-column script (say, show) where every claim has something on screen to back it
  - read the revised Activity 5 rubric for Node and Express, and spot the parts left over from the XAMPP version
  - explain why a package.json proves a dependency is installed but not that it is configured
  - place every module and activity of the course on one map from assets to evidence
sources:
  - {id: nu-ctinassl, scope: "Week 13/Script_OldStoreCollection_Video.txt (eight timed segments, opening to closing); Week 13/Course Project Specification (presentation requirements, submission requirements); Week 11/Self-Paced Activity 5 Security Hardening, revised copy (tasks 1-4, package.json upload, rubric rows: installed security dependencies, NodeJS + Express configuration, password protection, authorization and authentication, error reporting and logging, reporting and documentation; total score bands)"}
verified: false
---
# The project video, the MERN version of Activity 5, and the course in one map

## 1. The video script against the specification

The specification asks for a video that covers seven things. Two of them must be an "actual walkthrough": the screen designs and the secure coding and hardening work. The Old Store Collection script has eight segments with time estimates. Their sum is 615 seconds, about 10 minutes.

```text
 Specification asks for                     Script segment                     Gap
 ----------------------------------------   --------------------------------   ------------------------
 web application description                Opening, Overview (1:45)           none
 features                                   Core Features and UI (2:30)        none
 design, actual walkthrough                 Core Features and UI               narration only
 initial ZAP report                         folded into Threat Modeling        no report on screen
 threat model                               Architecture and Threat (1:30)     STRIDE named, not shown
 secure coding + hardening, walkthrough     Mitigations (2:00)                 lists headers, no code
 post ZAP report                            Results (1:00)                     claim, no output
 (not required)                             Reflections, Closing (1:30)        fine, keep it short
```

The script is clear and honest in places: it says plainly that checkout is not implemented. Its weak point is the same as the document's (lessons 04 and 05). It says that the post-assessment "showed" every medium and low alert was fixed, but it never shows the second report. A grader who watches the video cannot check that claim.

## 2. A two-column script

A walkthrough script has two columns. The left column is what you say. The right column is what the viewer sees at that moment. Each claim on the left needs evidence on the right.

| Say | Show |
|---|---|
| "The first scan found 13 alerts: 5 medium, 4 low, 4 informational." | ZAP Alerts tab, initial session, counts visible |
| "Registration ignores any role field sent by the client." | `register` handler in the editor; Postman request with `role: admin` returns a normal user |
| "Helmet sets the CSP, HSTS and nosniff headers." | Helmet block in server.js, then the Network tab showing those headers |
| "After the fixes, no medium alerts remain; one new low alert appeared." | ZAP Alerts tab, post session, side by side with the first |
| "Checkout is planned, not built." | the disabled checkout button |

Two practical rules:

1. **Record the evidence first, then write the narration over it.** A script written first tends to claim more than the screen shows.
2. **Keep to the time limit by cutting, not by speaking faster.** The reflection and closing segments are the first to shorten.

## 3. Activity 5, rewritten for MERN

Week 56, lesson 06 noted that Activity 5's rubric scored a XAMPP stack (Apache, MySQL, phpMyAdmin) while the course built a Node, Express and MongoDB app. The week 11 copy fixes most of that. The upload is now `package.json` instead of an Apache or PHP config file, and the six rubric rows are:

| Row | What earns 4 points |
|---|---|
| Installed security dependencies | Helmet, CORS, rate limiting and input validation configured, not just installed |
| NodeJS + Express configuration | server hardened, nothing left at its default |
| Password protection | strong, unique passwords for every service |
| Authorization and authentication | permissions follow least privilege; no insecure API endpoints |
| Error reporting and logging | no error details in production; useful logs |
| Reporting and documentation | accurate, detailed record of each technique |

Three parts were not updated:

1. **The top-band text still says XAMPP.** The "Exemplary" total band describes "comprehensive hardening of XAMPP".
2. **The score bands still do not add up.** Six rows at 4 points give 24, but the top band is still 21-25 (the same mismatch as before).
3. **Two Apache terms remain** in the Exemplary column: "directory listing disabled" and "server signature hidden". Their Express counterparts:

   | Apache term | Express counterpart |
   |---|---|
   | directory listing disabled | `express.static` never lists folders; do not add `serve-index` |
   | server signature hidden | remove `X-Powered-By` (Helmet does this) |
   | strong passwords for all services | MongoDB user password, JWT signing secret, admin seed account |

## 4. What package.json can and cannot prove

The activity asks for `package.json` as the configuration file. A package.json lists dependencies. It proves that `helmet` is installed. It does not prove that `app.use(helmet())` runs, and the rubric's Beginning level is exactly "installed but not configured". So the upload alone can only show the lowest passing level of the first row. Pair it with:

- the `server.js` lines that use each middleware;
- a header dump that shows the result;
- `npm audit` output, so the versions are known to be free of public vulnerabilities.

Also check where each package is listed. A security package in `devDependencies` is not installed in production.

## 5. The course in one map

```text
 KNOW WHAT YOU PROTECT        KNOW THE ENEMY              DECIDE                    BUILD AND PROVE
 ---------------------        ----------------------      ---------------------     ---------------------------
 CIA triad, assets            threats, attacks,           risk = likelihood x       secure coding (Guide 3, 4)
 (wk 55 L01)                  malware, passwords          impact, controls          server hardening (Act 5)
 law, ethics, privacy         (wk 55 L02-L03)             (wk 57 L01)               crypto: hashing, TLS, JWT
 (wk 55 L04-L05)              STRIDE threat model         policy, plans, IR/DR/BC   (wk 56 L01, wk 57 L02)
 policies, frameworks         (wk 56 L05)                 (wk 55 L06)               ZAP before and after
 (wk 55 L06)                  OWASP Top 10:2025                                     (wk 56 L05, wk 57 L05)
                              (wk 57 L03)                                           document + video (this week)
```

Read it left to right. You cannot protect what you have not listed. You cannot defend against threats you have not modelled. You cannot spend wisely without a risk estimate. And a control you cannot show evidence for does not count. The final project tests the last column, but it is graded on whether the first three columns drove it.
