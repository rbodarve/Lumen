---
id: w57-01-risk-identification-assessment-and-control
title: "Risk management: identify, assess, control, and the arithmetic behind it"
week: 57
order: 1
minutes: 45
objectives:
  - run the three steps of risk management (identification, assessment, control) for one small system
  - compute a relative risk rating, an SLE, an ALE and a cost-benefit value, and find the factor-of-ten error in the module's example
  - choose among defence, transfer, mitigation, acceptance and termination, and say when acceptance is legitimate
  - compare qualitative and quantitative analysis, benchmarking and baselining, and the main frameworks (ISO 27000, NIST, COBIT, CIS)
sources:
  - {id: nu-ctinassl, scope: "Week 11/Module 4 Risk Management.pdf, Lesson 1 (know yourself and the enemy, communities of interest, asset identification and attributes, inventory and categorisation, data classification, valuation, weighted factor analysis, threat assessment, vulnerabilities, loss frequency, loss magnitude, risk calculation examples A and B, residual risk and appetite, ranked worksheet, five control strategies, justification, SLE, ARO, ALE, CBA formula); Lesson 2 (qualitative versus quantitative, DREAD 1-3 scale, EF/SLE/ARO/ALE laptop example, benchmarking, best practices, baselining, feasibility studies); Lesson 3 (frameworks: ISO 27000, NIST SP 800-53, 800-171, CSF, SP 1800, COBIT, CIS Controls, HITRUST, GDPR, COSO)"}
verified: false
---
# Risk management: identify, assess, control, and the arithmetic behind it

Module 4 follows the textbook's risk chapter, framed by Sun Tzu: know yourself (your assets and their weaknesses) and know the enemy (the threats). Risk management has three steps:

```text
 identification            assessment                     control
 assets, threats,   -->    likelihood x impact,   -->     defend, transfer, mitigate,
 vulnerabilities           rank, compare to appetite      accept or terminate; then monitor
```

## Identification

- **Inventory assets** in all six components (week 55, lesson 01): people (by role, not by name, as the module advises), procedures, data, software, hardware, networks. Record useful attributes: owner, location, version, classification.
- **Classify data.** A simple scheme has three levels: confidential (need-to-know), internal (staff and authorised contractors), external (approved for public release). Categories must be comprehensive (every asset fits somewhere) and mutually exclusive (each fits in one place).
- **Value and prioritise.** Ask which asset is most critical, earns the most, would cost most to replace, or would embarrass the organisation most if revealed. **Weighted factor analysis** scores each asset on a few criteria (0.1 to 1.0) and multiplies by criterion weights; the sum ranks the assets.
- **Assess threats and list vulnerabilities** per asset: which of the twelve threat categories (week 55, lesson 02) apply, and through which weaknesses. Brainstorm in a mixed group; the list depends on who is in the room.

## Assessment: the module's formula

The module computes a relative risk rating:

> risk = (likelihood x attack success probability) x (asset value x share of the asset lost) + uncertainty

**Loss frequency** is the first bracket; **loss magnitude** is the second. The uncertainty term adds the stated inaccuracy: if the estimates are 90% accurate, add 10% of the result.

The module's two examples:

- **Asset A**, an e-commerce database: likelihood 10%, success 50%, value 50, all of it lost, 90% accurate. Risk = (0.10 x 0.50) x (50 x 1.0) = 2.5, plus 10% = **2.75**. Correct.
- **Asset B**, a personnel database behind a firewall: likelihood 1%, success 10%, value 25, half lost, 90% accurate. The module writes (0.1% x 12.5) = 0.125. But 0.1% of 12.5 is **0.0125**, and with the 10% uncertainty the rating is **0.01375**, not 0.1375. The conclusion (A is far riskier) survives; the gap is 200 times, not 20.

Exercise e1 recomputes both. Two caveats on the formula itself: the numbers are relative scores, not money; and treating uncertainty as "add 10%" is a convention. Uncertainty really means a range (the true value could be lower as well as higher), which is why serious quantitative work reports intervals.

The output is a **ranked vulnerability risk worksheet**. Compare each row's **residual risk** (what remains after current controls) with the organisation's **risk appetite** (how much risk it is willing to carry).

## Quantitative: SLE, ARO, ALE and CBA

When you can put money on the values:

- **Exposure factor (EF)**: the share of the asset lost in one incident (0-100%).
- **Single loss expectancy**: SLE = asset value x EF.
- **Annualised rate of occurrence (ARO)**: expected incidents per year; once in 10 years is 0.1, ten times a year is 10.
- **Annualised loss expectancy**: ALE = SLE x ARO.
- **Cost-benefit analysis**: CBA = ALE(before the control) - ALE(after) - annual cost of the control. Positive means the control pays for itself.

The module's laptop example: data worth $100,000, EF 0.3, so SLE = $30,000; ARO 0.5 (once in two years), so ALE = $15,000 per year. Suppose regular encrypted backups cost $2,000 a year and cut the EF to 0.05: ALE after = $100,000 x 0.05 x 0.5 = $2,500, and CBA = 15,000 - 2,500 - 2,000 = **$10,500** a year in favour. Exercise e2 computes this.

**Qualitative** analysis uses categories (high, medium, low) when good numbers do not exist, which is most of the time in information security. Do it first on every project; go quantitative where data exist or a large spending decision needs it. The module's qualitative example is DREAD on a 1-3 scale, summed: 12-15 high, 8-11 medium, 5-7 low. (week 56, lesson 05 used the 0-10 averaged variant; state which one you use.) The module calls DREAD both qualitative and "quantitatively assesses"; it is really a semi-quantitative score of qualitative judgements.

## Control: five strategies

| Strategy | Means | Blog example |
|---|---|---|
| Defence (avoidance) | prevent exploitation: policy, training, technology | hash passwords; ignore `role` at registration |
| Transfer | shift risk to others: insurance, outsourcing, contracts | use Atlas's managed backups and its SLA instead of running your own database |
| Mitigation | reduce the impact: IR, DR and BC plans | tested backups and an incident runbook |
| Acceptance | knowingly do nothing more | accept a low ZAP alert after analysis |
| Termination | stop the risky activity | drop the public user list feature |

Acceptance is legitimate only after the risk was measured, the probability and damage estimated, a cost-benefit analysis done, and the decision taken on purpose. Unexamined risk is not "accepted"; it is ignored. Real programmes combine strategies. Current NIST guidance names the responses accept, avoid, mitigate, and share or transfer: the same ideas under slightly different labels.

Controls also need non-economic feasibility: **organisational** (fits strategy), **operational** (users accept it; involve them), **technical** (you can run it), **political** (it is possible within the organisation).

## Benchmarking and baselining

**Benchmarking** compares your practices with peers, by metrics (attacks, staff hours, spending) or by process (standards of due care, best practices). Its weaknesses: organisations rarely share incidents, no two are alike, and best practices age fast. **Baselining** compares your own current performance with your past; your first risk assessment becomes the baseline, so make it accurate.

## Frameworks

- **ISO/IEC 27000 series**: certifiable management system (27001) plus guidance (27002 and many topic standards, such as 27018 for cloud privacy and 27037 for digital evidence). One correction: ISO does not certify or approve certifiers. Independent certification bodies audit organisations, and national accreditation bodies accredit those certifiers.
- **NIST**: SP 800-53 (control catalogue, required for U.S. federal systems), SP 800-171 (for contractors handling sensitive government data), the CSF (first issued in 2014 for critical infrastructure; version 2.0 of 2024 is for any organisation and adds a Govern function), SP 1800 (practice guides).
- **COBIT 2019** (ISACA): IT governance, popular for Sarbanes-Oxley audits. **CIS Critical Security Controls** (version 8, now 8.1): a prioritised technical checklist, useful for small organisations. **HITRUST**: health sector. **COSO**: internal control and enterprise risk.
- **GDPR** is listed as a "framework of security requirements". It is a law (week 55, lesson 05). Its security article asks for "appropriate technical and organisational measures" without prescribing specific controls such as MFA; frameworks help you show that your measures are appropriate.

The module's closing line is fair: the only bad choice is choosing none.

## Summary

- Identify assets, threats and vulnerabilities; assess loss frequency x loss magnitude; control with five strategies.
- Module example B is 0.0125 before uncertainty (0.01375 after), not 0.125.
- SLE = AV x EF; ALE = SLE x ARO; CBA = ALE before - ALE after - annual control cost.
- Acceptance must be a measured decision; most programmes mix strategies.
- ISO certification comes from accredited bodies, not ISO; GDPR is a law, not a framework.
