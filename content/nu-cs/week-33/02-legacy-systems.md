---
id: w33-02-legacy-systems
title: "Legacy systems: why old software survives, and how to decide its fate"
week: 33
order: 2
minutes: 35
objectives:
  - explain why replacing a legacy system is risky and why changing it is expensive
  - describe a legacy system as six socio-technical layers and say why one layer rarely changes alone
  - choose an evolution strategy from the quality and business-value quadrants
  - plan a business-value assessment that collects several stakeholder viewpoints
sources:
  - {id: nu-ccsfen2l, scope: "Week 6/Legacy Systems.pdf (definition, replacement risks, change costs, legacy dilemma, socio-technical structure and layered model, legacy data, function-oriented design, assessment strategies, quality/value categories, business value and quality assessment, system measurement, key points)"}
verified: false
---
# Legacy systems: why old software survives, and how to decide its fate

Syllabus week 2 is about maintenance and evolution, and course outcome 1 asks teams to improve an *existing* program. The Legacy Systems deck explains what makes existing software hard to change and gives a simple way to decide what to do with it.

## The dilemma

A legacy system is an old system that is still vital to an organisation. Replacing it is risky:

- it rarely has a complete specification, and many changes over the years were never documented;
- business processes depend on it;
- it may contain business rules that exist nowhere else;
- new development may fail.

Keeping it is expensive:

- different teams wrote different parts in different styles;
- the language or platform may be obsolete;
- documentation is out of date;
- years of patches have damaged its structure;
- old tricks that saved memory or time make the code hard to read;
- its file formats may not fit modern tools.

So the organisation pays either way. The deck's point is that the choice should be made deliberately, not by default.

## More than software

The deck treats a legacy system as a socio-technical system in six layers:

```text
business policies and rules      constraints on how the business operates
business processes               work that relies on the system
application software             several programs
application data                 often critical business information
support software                 operating system, utilities, database
system hardware                  possibly a mainframe
```

In principle each layer could be replaced alone. In practice it rarely can: new support software offers facilities the applications must change to use, new software may be slower and force new hardware, and old hardware interfaces may not exist in new systems. A small migration (say, from flat files to a database) can ripple up to the applications and the processes that depend on their outputs.

Most legacy systems were designed before object-oriented methods, using **function-oriented design** with an input–process–output structure. A team asked to "apply a design pattern" to such code (course outcome 1) is often first finding the objects that the original design never had.

## Choosing a strategy

The deck offers four strategies: scrap the system and change the business process, keep maintaining it, re-engineer it to improve maintainability, or replace it. The choice depends on two judgements, **quality** and **business value**:

| | low business value | high business value |
|---|---|---|
| **high quality** | replace with an off-the-shelf product, scrap, or maintain | keep it, with normal maintenance |
| **low quality** | scrap | re-engineer, or replace if a suitable system exists |

The hard case is the bottom right: a system the business needs that is expensive to keep. That is where re-engineering pays.

## Assessing value and quality

**Business value** should come from several viewpoints: end users, business customers, line managers, IT managers and senior managers. Interview each group and collate the results. A system that end users depend on daily may look worthless to senior managers who never see it, and the reverse.

**Quality** has three parts:

- **business process**: is there a defined process, is it followed, and does the software support it well?
- **environment**: how reliable and expensive to maintain are the hardware and support software?
- **application**: how good is the software itself?

Measurements help: the number of change requests, the number of different user interfaces, and the volume of data. A rising rate of change requests on one module is a strong sign of low quality there.

```python
def strategy(quality, value, threshold=5):
    high_q, high_v = quality >= threshold, value >= threshold
    if high_q and high_v:
        return "maintain"
    if high_v:
        return "re-engineer or replace"
    if high_q:
        return "replace with COTS, scrap or maintain"
    return "scrap"
```

The scores are judgements, not measurements, so the threshold should be agreed before the scoring starts, and a system close to the line deserves a second look.
