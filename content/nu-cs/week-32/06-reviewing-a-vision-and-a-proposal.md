---
id: w32-06-reviewing-a-vision-and-a-proposal
title: "Reviewing a vision statement and a project proposal"
week: 32
order: 6
minutes: 35
objectives:
  - check a vision statement slot by slot against Moore's template
  - tell a key benefit from a feature list, and a checkable difference from marketing
  - "find the gaps in a proposal: tense, success criteria, scope limits and links"
  - write a vision and success criteria that a team could test at the end of the course
sources:
  - {id: nu-ccsfen2l, scope: "Week 3/Vision Statement.pdf (a team's e-commerce vision in Moore's template); Week 3/Project-Proposal-Software-Engeneering.pdf (Software Engineering 1 proposal: problem statement, objectives, project scope, architecture and UML links, presentation link, UI mockup list); Week 2/Software Products.pdf (Moore's template, iLearn example)"}
verified: false
---
# Reviewing a vision statement and a project proposal

The Week 3 folder holds two documents for the same course project: an online shop for games, gaming peripherals and collectibles, based on a real gaming retailer. One is the vision statement written for Software Engineering 2. The other is the proposal from Software Engineering 1 that the project grew from. This lesson reviews both the way a product owner would, using the tools of lesson 04. It names no team members.

## The vision, slot by slot

The statement follows Moore's template in order, which is a good start. Each slot can now be checked against its job.

| Slot | What the statement does | Verdict |
|---|---|---|
| FOR | gamers, tech enthusiasts and collectors | clear, though three groups with different needs |
| WHO | need an easy, reliable way to browse, filter, search and buy online | a need, stated well |
| THE … is a | a specialised online platform | fine |
| THAT | "a seamless shopping experience", then search, filters, recommendations, payment options, a cart, product descriptions, order tracking | a vague benefit buried in a feature list |
| UNLIKE | generic marketplaces, which are said to lack tailored features | names real alternatives; the claim is not supported |
| OUR PRODUCT | high-quality products, browsing for tech-savvy users, exclusive limited editions | mostly about the shop's stock, not the software |

Three problems follow.

**THAT should be one reason to buy.** "A seamless shopping experience" is what every shop promises, and every e-commerce site has search, filters, a cart and payment. Listing them says what the team plans to build, which belongs in the backlog (lesson 05), not why a customer would switch. A benefit sounds like "finds the right part for your setup in under a minute" or "never sells you a peripheral that does not fit your console". Compare the iLearn example in the deck: one benefit, teachers configure the environment themselves.

**UNLIKE makes a claim nobody checked.** The large marketplaces do have category filters and brand stores for gaming products. The claim may still be true in some way, but a vision should state the gap precisely (for example, no compatibility check between consoles and accessories) so that the team can test it with users.

**OUR PRODUCT is about the business.** Product quality and exclusive merchandise come from the retailer's supply chain. A software team cannot build them. The one software difference, browsing optimised for tech-savvy users, is too vague to test. The closing sentence, calling the shop the "ultimate destination", is marketing; Moore's template ends at the difference.

## The proposal

The Software Engineering 1 proposal has a problem statement, objectives, a scope, links to an architecture diagram and UML diagrams, a presentation link, and a list of UI mockups.

**What works.** The problem is specific: the old site lacked clear categories, so customers struggled to find peripherals, games or collectibles. The scope is concrete: three new categories with subcategories, a new colour palette and typography, and new listing and detail layouts with a quick view.

**What is missing or weak.**

- **Tense.** The objectives describe the work as already done ("we aimed", "the improvement project focused"). A proposal states what will be done, so a reader can later compare plan and result.
- **No success criteria.** "Increasing user satisfaction" and "easier to locate" cannot be checked. Measurable versions would be: a test user finds a named headset in three clicks or fewer; eight of ten test users complete a purchase without help; the new pages pass a colour-contrast check.
- **No out-of-scope list.** The vision later promises recommendations, multiple payment methods and order tracking. The proposal's scope has none of them. Without a written "not in scope" list, the project grows silently between the two documents.
- **The diagrams are behind links.** The architecture diagram and both sequence diagrams point to the same short link, and the class diagram and the use case diagram share another. Either one link opens a page with several diagrams, or some diagrams are missing. A reader cannot tell. The presentation is an edit link to a design tool, which may stop working or may let any reader change it. A proposal should include its diagrams as figures and link only to read-only copies.
- **A real company as an imagined client.** The proposal speaks for the retailer's needs, but nothing shows that the retailer took part. That is the "comparable development" case from lesson 04: the team is its own client, and its statements about the client's problems are assumptions to test with users.

## What this means for Software Engineering 2

The course outcomes (lesson 04) ask the team to improve existing software, test it against written test cases, manage changes and demonstrate the result. All four depend on the gaps above. A test case needs a success criterion. A changed specification needs a baseline scope. A demonstration convinces only if the vision says what to look for. Fixing the vision and the proposal is therefore the first piece of Software Engineering 2 work, not paperwork left over from the last course.
