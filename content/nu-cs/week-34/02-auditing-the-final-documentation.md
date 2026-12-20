---
id: w34-02-auditing-the-final-documentation
title: "Auditing the final documentation: does each claim have evidence?"
week: 34
order: 2
minutes: 35
objectives:
  - check that a document's vision, scope and limitations agree with each other
  - spot technical claims that are wrong in their terms, such as decrypting a password hash
  - match each claim in a conclusion to a section, figure or test that supports it
  - judge a reference list against the course's citation rules
sources:
  - {id: nu-ccsfen2l, scope: "Week 14/Loop-Project-Documentation-Soft-Eng-2.pdf (executive summary, objectives, scope and limitations, vision statement, architectural design and system structure figures, coding standards, tools and technologies, user guide security notes, summary of outcomes, references); Week 7/Documentation Instruction.pdf (APA rules)"}
verified: false
---
# Auditing the final documentation: does each claim have evidence?

The Week 14 folder holds one team's final Software Engineering 2 documentation for its e-commerce shop. It follows the eleven-section outline from week 33 closely, and much of it is solid: clear scope and limitations, functional and non-functional requirements, five sprints with goals and deliverables, a 17-case test table and a 16-item bug log. This lesson reads it the way a reviewer would: section by section, asking whether each claim agrees with the rest of the document and has evidence behind it. It names no team members.

## Vision, scope and limitations disagree

The vision statement is the same one reviewed in week 32, with the shop's new name. It still promises personalised recommendations, "secure payment methods with multiple options" and a section to "track and manage" orders. The same document's limitations say:

- no online payment gateway: cash on delivery only;
- no order tracking or automated notifications;
- and recommendations appear only under future work.

A reader who starts with section 5 is promised three features that section 3 rules out. The fix is small: rewrite the vision for the product that was built, and move the rest to the roadmap. Week 32 lesson 06 gives a template.

## Two architectures

Figure 2 and its text describe **four** layers: presentation, business, data access and database. Figure 19 describes **three**: frontend, backend and database. Both can be true if the business and data-access layers both live in the Next.js API routes. But the document never says so, so a reader cannot tell which picture to trust. One architecture figure, with a sentence that maps each layer to its folder in the project structure (Figure 14), would settle it.

## Claims that are wrong in their own terms

Four technical sentences say something different from what the team almost certainly built:

| Claim | Problem |
|---|---|
| the hashed password "is decrypted during login and compared" | bcrypt hashes cannot be decrypted. Login hashes the entered password with the stored salt and compares the two hashes. |
| SSR "for static pages", SSG "for any dynamic content (e.g. user-specific cart, orders)" | The usual split is the reverse. Static generation builds pages at build time, so it cannot show one user's cart. |
| "Passwords are encrypted for security" (user guide) | They are hashed. Encryption can be reversed with a key; hashing cannot. |
| secrets "stored securely in a .env file", shown in Figure 16 | A .env file is safe only if it is kept out of version control and out of documents. A screenshot of it in a submitted report may expose the secrets themselves. |

The first and third are about words, but security words have exact meanings, and a grader for course outcome 2 (legal and ethical judgement) will notice. The fourth may be a real leak. If Figure 16 shows real values, the team should rotate the database password and the JWT secret.

## A conclusion that outruns the evidence

The summary of outcomes says the system "successfully met both functional and non-functional requirements". It credits "NextAuth.js and JWT" for authentication and mentions "caching mechanisms and API response optimization".

- NextAuth.js appears nowhere else. The development section describes custom bcrypt and JWT endpoints.
- No section describes caching.
- The non-functional requirements include handling "multiple concurrent users efficiently" and "fast response times". None of the 17 test cases measures concurrency or response time.

Each claim in a conclusion should point back to a section, figure or test. The functional claims do, through the test table. The non-functional ones should either cite a measurement (for example, "the product list loads in under one second with 20 simultaneous users, measured with a load-testing tool") or be moved to future work, which already lists "comprehensive testing and monitoring".

## References

The reference list has two entries, both YouTube videos: one on setting up Git LFS for Unity projects, one on building a movie app with Next.js. The course textbooks (Sommerville, Pressman, Farley) are not cited, although the vision follows Moore's template from Sommerville's deck and the sprint planning follows Scrum. The documentation for Next.js, MongoDB, Mongoose and bcrypt is not cited either. The documentation instruction asks for APA citations of "books, articles, and online resources". A useful rule: cite every source whose idea or method you used, and nothing you did not use. A Unity-specific video in a Next.js project fails the second half.
