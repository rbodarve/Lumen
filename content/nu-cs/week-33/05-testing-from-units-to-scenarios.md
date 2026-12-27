---
id: w33-05-testing-from-units-to-scenarios
title: "Testing from units to scenarios: partitions, features and end-to-end pathways"
week: 33
order: 5
minutes: 40
objectives:
  - choose unit tests from equivalence partitions, including partitions of invalid input
  - tell interaction tests from usefulness tests in feature testing
  - derive end-to-end pathways from a scenario, each with an expected result
  - say what release testing, automated tests, test-driven development and security testing each add
sources:
  - {id: nu-ccsfen2l, scope: "Week 9/Software Testing.pdf (testing and its limits, programming and understanding errors, functional testing stages, unit testing and equivalence partitions, Program 9.3 namecheck tests, feature tests: interaction and usefulness, sign-in with Google example, system and release testing, scenarios and end-to-end pathways, automated testing with arrange/action/assert, GUI vs API testing, TDD, security testing); Week 9/Loop Scenario.pdf and LOOP-Scenario-Based-Testing.pdf (a team's shopping scenario and eight pathways)"}
verified: false
---
# Testing from units to scenarios: partitions, features and end-to-end pathways

Syllabus week 9 covers testing and continuous integration, and course outcome 2 asks for test case documents. The Week 9 folder has Sommerville's testing chapter and one team's scenario with its end-to-end pathways. This lesson builds up from single functions to whole user journeys and then reviews the team's pathways.

## What a passing test shows

A test runs the program on chosen inputs and compares what it does with what you expected. A pass shows only that the program works *for those inputs*. You can generalise only if the inputs represent a larger set. Failures have two causes: **programming errors** (you wrote a fault) and **understanding errors** (you misunderstood what the program should do). Unit tests catch the first kind. The second kind only shows up when someone checks the feature against what users need.

## Units and partitions

Functional testing is staged: units first, then larger and larger integrations, then the whole system. For a unit, pick inputs from **equivalence partitions**, which are sets of inputs the code should treat the same way. Include **incorrectness partitions** too, inputs that should be rejected.

The deck's 14 unit tests for `namecheck` cover the obvious partitions: too short, too long, a digit, spaces, a leading hyphen or quote, a double hyphen, a quoted string. Lesson 04 found partitions that no test covers: accented letters, a trailing newline, a trailing hyphen, and a real name with two apostrophes (the only two-apostrophe test is the malicious "Thisis'maliciouscode'"). The real code fails on all four. One test checks nothing: `test_shortname` runs `assertTrue('Sx')` without calling `namecheck`, so it passes whatever the code does. That is the value of listing partitions from the *rules*, not from the code: the code's author tests what the code was written to do.

One of the deck's tests is named `test_thiswillfail`. It asserts that "O Reilly" is accepted, and it fails on purpose to show what a failure looks like. In a real suite, a test that is known to fail should be fixed, marked as an expected failure, or deleted. Otherwise people learn to ignore red results.

Each automated test has three parts: **arrange** (set up the inputs and state), **action** (call the unit) and **assert** (check the result). Features should be reachable through an API as well as the GUI. That way most tests can skip the GUI, which is slow to automate.

## Features

A feature is usually built from several units, sometimes by different developers. Feature tests are of two kinds:

- **interaction tests** find misunderstandings between the units' developers, which unit tests cannot see;
- **usefulness tests** check that the feature does what users want. The deck's example: a sign-in-with-Google feature that signs users up for emails unless they opt out passes every functional test, but users would want opt-in.

## Scenarios and pathways

System testing uses **scenarios**: stories of real use. From a scenario you derive **end-to-end pathways**, sequences of actions from the start of a task to its end, and you run them on each new version. **Release testing** goes one step further: it runs in the real operating environment and decides whether the system is good enough to ship.

The team's scenario follows one shopper, who logs in, searches for a gaming mouse, compares options and adds one to the cart, then filters the collectibles section for one brand, adds a figure, checks out, gets a confirmation and follows the order until it arrives. From it the team derived eight pathways.

**What works.** The pathways go beyond the happy path. Several stop part-way ("searches and quits"), one removes items from the cart, and one cancels an order before shipping.

**What to fix.**

- **No expected results.** "User reviews cart and checks out" is an action, not a test. Each pathway needs the result that makes it pass, for example "the confirmation shows both items, the right total and an order number, and the order appears in Order Tracking as Processing".
- **Pathways the scenario never mentions.** Viewing customer reviews (pathway 4) and cancelling an order (pathway 8) are not in the scenario. Either the scenario grows, or a second scenario covers them, so each pathway can be traced to a user need.
- **No failure paths.** There is no wrong password, no declined payment, no out-of-stock item and no lost connection during checkout. Those are the incorrectness partitions at system level, and they are where shops lose orders and money.
- **Untestable endings.** "The items arrived as expected" happens outside the software. The software can only show the status change. The two versions of the scenario also differ: one mentions home delivery and statuses from Shipped to Delivered, the other does not. The pathways should follow one version.

## TDD and security

**Test-driven development** writes the test before the code. It links every test to a piece of code, so the tests can be read as a specification, and debugging points straight at the last increment. It works best for units and is hard to apply to GUIs. **Security testing** aims to show that the system resists attacks on its availability, malware injection, and theft or corruption of data and identity. Input validation from lesson 04 is its first line.
