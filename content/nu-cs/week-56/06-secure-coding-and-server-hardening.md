---
id: w56-06-secure-coding-and-server-hardening
title: "Secure coding practices and server hardening, applied to a MERN app"
week: 56
order: 6
minutes: 45
objectives:
  - apply the five secure-coding areas of Activity 4 to the blog, with one concrete code change per area
  - translate Activity 5's XAMPP and Apache hardening rubric into the equivalent steps for Node, Express and MongoDB Atlas
  - check an HTTP response for missing security headers and leaked server details
  - keep secrets and personal data out of logs, and find the scoring and naming errors in both templates
sources:
  - {id: nu-ctinassl, scope: "Week 10/Self-Paced Activity 4 Secure Coding Practices.pdf (input validation and data sanitization, authentication and session management, authorization and access control, secure data storage and encryption, error handling and logging; checklist, code snippets, source zip; rubric with six criteria and bands); Week 10/Self-Paced Activity 5 Server Hardening Technique.pdf (hardening server, database and network based on the vulnerability report; checklist; configuration file; rubric on XAMPP services, Apache configuration, passwords, file and directory permissions, error reporting and logging)"}
verified: false
---
# Secure coding practices and server hardening, applied to a MERN app

Activity 4 fixes the code; Activity 5 fixes the environment the code runs in. Both start from your ZAP report and threat model (lesson 05), and both feed the course project's checklists (lesson 03).

## Activity 4: five areas, one concrete change each

The activity follows the OWASP Secure Coding Practices checklist, grouped into five areas. For each, here is what it means for the Guide 4 blog (lessons 01-02) and a change you can show as a code snippet.

| Area | Principle | The blog's change |
|---|---|---|
| Input validation and sanitisation | validate on the server, by allowlist: type, length, format; reject the rest | validate `postId` with `ObjectId.isValid`, cap comment length, check that fields are strings (blocks `{"$ne": null}`), ignore `role` at registration |
| Authentication and session management | slow salted password hashes; short-lived sessions; secure token handling | bcrypt at register and login; no fallback JWT secret; tokens of 15-60 minutes; logout that invalidates (token version); rate-limit `/api/auth` |
| Authorisation and access control | deny by default; check on the server for every request; least privilege | `protect` and `admin` on every write route, including the PUT and DELETE routes you add (Guide 4 does not define them, lesson 02); author from `req.user`; `/api/users` never returns passwords |
| Secure data storage and encryption | encrypt in transit and at rest; manage keys outside the code | HTTPS everywhere; Atlas encrypts storage at rest by default; secrets in environment variables, not the repository |
| Error handling and logging | fail closed; generic messages to clients; detailed logs on the server; no secrets in logs | one JSON error handler that logs the stack and returns "Something went wrong" plus a reference ID; log logins, failures and admin actions; redact passwords and tokens |

Two of the rubric's top descriptors need a closer reading:

- **"End-to-end encryption for data at rest and in transit"**. End-to-end encryption means only the two endpoints (for example, two users of a messaging app) can decrypt, not the server. A blog server must read its own data, so it cannot be end-to-end encrypted. What the rubric means is encryption in transit (TLS) and at rest (encrypted storage, encrypted backups) with proper key management. Use those words in your report.
- **MFA** appears already at the "Proficient" level for authentication. For a student MERN app, TOTP (an authenticator-app code) is the realistic option; libraries such as `otplib` implement it. If you skip it, say so and why.

**Logging without leaking.** Logs are often read by more people than the database, and kept longer. The Guide 4 middleware logs user IDs on every request and prints token errors. Never log passwords, full tokens, or session cookies; mask personal data where you can (week 55, lesson 05). Exercise e2 writes a redaction filter.

## Activity 5: the rubric assumes XAMPP

Activity 5's rubric scores XAMPP: Apache configuration (directory listing off, server signature hidden), MySQL and phpMyAdmin passwords, and the activity asks for an `http.config` file (Apache's file is actually `httpd.conf`, and PHP's is `php.ini`). But the course's application is the MERN blog: Node and Express, with MongoDB Atlas. The principles carry over; the files do not. Translate each criterion and say so in your report:

| Rubric criterion (XAMPP) | MERN equivalent |
|---|---|
| Service management: only required services running | run only the API and the frontend server; close unused ports; do not expose MongoDB to the internet (Atlas IP allowlist instead of 0.0.0.0/0) |
| Apache configuration: no directory listing, no server signature | Express: `app.disable("x-powered-by")` or the `helmet` middleware, which also sets security headers; serve the React build as static files only |
| Password protection: strong, unique passwords for MySQL, phpMyAdmin | a unique, strong Atlas database user with access to one database only (not the guide's shared `blog_admin`); long random `JWT_SECRET` |
| File and directory permissions: least privilege | run Node as an unprivileged user, never as root or Administrator; the secrets file readable only by that user; no secrets in the frontend bundle |
| Error reporting off in production; useful logs | `NODE_ENV=production` (Express then hides stack traces); structured logs (for example `pino`) to a file or service |

Add what the XAMPP rubric does not cover but your ZAP report will flag:

- **HTTPS** in front of the app, usually through a reverse proxy (nginx or Caddy) that terminates TLS and adds **HSTS**.
- **Security headers**: `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, frame protection (`X-Frame-Options` or CSP `frame-ancestors`), `Strict-Transport-Security`, `Referrer-Policy`. Exercise e1 checks a response for them.
- **Dependencies**: `npm audit` and updates. The Guide 4 `package.json` pins Express 4 and Mongoose 7; check that the versions you deploy still receive security fixes.
- **Rate limiting** on login and comment endpoints.

## Template errors

- **Scoring**: both rubrics have six criteria at 0-4, a maximum of 24, yet the top band is "Exemplary 21-25". A 25 is impossible, and the bands are slightly harder to reach than they look.
- **Numbering**: Activity 4 says it builds on "Laboratory Activity 2 (Web Application Development)" (web app development was Activity 1), its file-name convention ends in "Activity3", and it repeats the "submit the OWASP ZAP HTML report" line from Activity 2. Follow the intent: Activity 4 file name, your source zip, and the ZAP report only if asked.
- **Platform**: Activity 5 scores a XAMPP stack the course never built; translate as above.

## Summary

- Five coding areas: validate input on the server, hash passwords and shorten sessions, authorise every request, encrypt in transit and at rest, handle errors generically and log safely.
- "End-to-end" is the wrong term for a server-side app; say in transit and at rest.
- Activity 5's XAMPP criteria map to Express settings, helmet, Atlas users and IP lists, an unprivileged Node user and `NODE_ENV=production`.
- Add HTTPS with HSTS, security headers, `npm audit` and rate limits.
- Both rubrics top out at 24 while their bands go to 25.
