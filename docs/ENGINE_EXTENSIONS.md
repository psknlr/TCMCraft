# Engine extensions TCMCraft needs from ClinicalCraft

The design (DESIGN §1, §10) keeps TCM knowledge in this content pack and puts mechanisms that other clinical
domains could use into the shared engine. Phase 1 was built with what ClinicalCraft offered at revision
`4569808889ca`, with workarounds. This page lists the engine features that replace them, in rough priority order:
for each, what the pack did before, what the engine now provides, and how the pack uses it — or, for what is still
open, a proposed shape that follows ClinicalCraft's conventions (zod schema first, a pure engine in `core`, one tool
path in `agent`, conditions usable in rubrics, and a doc contract).

## Status

| § | Extension | Status | Pack (content 0.3.0) |
|---|---|---|---|
| 1 | Capability vocabulary for TCM, dispensing devices | **Done** | catalog capabilities and device operations; the TCM acts gated on their kit |
| 2 | Prescriptions as versioned, executable records | **Done** | every case's herbal prescription |
| 3 | Evidence with source, time and quality; tongue images | **Done** for results, findings and tongue pictures; pulse waveforms and voice open | kiosk photo, recaptures, inspections, questionnaires, diaries, the senior's note, the smartwatch |
| 4 | Structured interpretations and multiple acceptable solutions | Open | — |
| 5 | Acupuncture as a procedure | Open | — |
| 6 | Longitudinal episodes | **Partly done**: facts that follow the record, `phase` on `intervened`; episodes with simulated time open | review answers and findings that follow what was done |
| 7 | Autonomous outpatient roles | **Done** | the dispensary reviews and supplies on its own; the assistant brings the cart |
| 8 | TCM benchmark suite | Open | — |

The implemented items are in ClinicalCraft on branch `claude/inspiring-davinci-0hvmwi`; the pack is checked against
the revision in `tools/clinicalcraft.rev` (CI: `.github/workflows/check.yml`). Contracts: ClinicalCraft's
docs/PRESCRIPTIONS.md (§1, §2), docs/STUDIES.md §8 and docs/CASE_AUTHORING.md §5.2 (§3), docs/CASE_AUTHORING.md §3.1
(§6), docs/TEAM.md §5 (§7).

## 1. Capability vocabulary for TCM — done

- **Before.** `CAPABILITIES` had no TCM entries, so the cases required only canonical capabilities. The acupuncture
  cart, tongue-imaging station, TDP lamp and decoction machine were drawn and tagged but gated nothing; six of the ten
  TCM equipment types had `interaction.kind = none`, none had a device `behavior`, and in embodied mode dispensing
  succeeded at the patient's side without anyone operating the herb cabinet or the granule dispenser (audit
  2026-11-12).
- **Engine.** Canonical capabilities `acupuncture`, `moxibustion`, `cupping`, `tuina-couch`, `tongue-imaging`,
  `tcm-dispensing` and `decoction`; a device operation can write the prescription record
  (`clinical: { tool: "dispense", item: "prepare" | "pick" | "check-label" | "dispense" }`).
- **Pack.** The catalog (`tools/content-gen/clinic.py`): the acupuncture cart provides `acupuncture`, the couch
  `tuina-couch`, the tongue-imaging station `tongue-imaging`, the decoction machine `decoction`, and the herb cabinet
  and granule dispenser `tcm-dispensing` with the four dispensing operations (select the version, pick, check the label,
  supply) and the tag of the form they make (`decoction-pieces`, `granules`). The TDP lamp is a heat lamp, not
  moxibustion: it stays tagged only. The cases' acts need their kit: `acu-prep` and `acu-insert` the cart, `tuina` the
  couch, `tongue-recapture` the station.

## 2. Prescriptions as versioned, executable records — done

- **Before.** Version 1, version 2 (two forms), supply and counselling were separate interventions; the version check
  was a checklist step's `contraindicatedWhen`, the dispensary's query a record that appeared once version 1 existed,
  and the two forms of version 2 were made mutually exclusive. Items, doses, units and stock were prose; a third version
  or a query raised by the dispensary on its own could not be represented; a retried "dispense" was stopped only by
  `maxDoses`; and a record could not say which version was supplied, so the dispensing records named the version
  without its ingredients.
- **Engine.** A case's `prescriptions[]`: products (identity, part used, processing, the regulatory class as free
  text, unit, usual daily dose, stock with batch and expiry, look-alikes), formulations (form, route, the label's
  frequency, doses per day, days, lines with daily doses; `signableWhen` with a `refusal`), the dispensary's review
  rules, and authored supply deviations. Signing makes the next version and supersedes the one before; the review's
  findings (stock, unit, dose, duplicate, the case's rules) are computed by the engine; only the current confirmed
  version is supplied, once; requests are idempotent by key; a refused attempt is an accepted action recorded with its
  reason. What a supply got wrong is on the record, found by reading it. Conditions
  `{"prescription": {status, current, signed, dispensed, versions, queried, acknowledged, refused, discrepancy,
  labelChecked, supplyRead}}` — `refused` can name the step and the formulation.
- **Pack.** Every case's herbal prescription is a record (`tools/content-gen/herbs.py`: the granule products with
  their 2020 Pharmacopoeia daily ranges):
  - `sg-lbp`: 桑寄生 out of stock with the dispensary's note, and a history rule for 当归 and 川芎 while his aspirin is
    not on the record; version 2 names 槲寄生 or leaves 桑寄生 out; tcm-sg-lbp-03's label error is a hidden supply
    deviation (printed once daily, unchecked) that the learner finds by reading the supply; tcm-sg-lbp-04's version 3
    is a formulation signable only at the review.
  - `sg-gi`: the liquorice query is an interaction rule above 3 g a day; at the review a version 3 without liquorice
    replaces a 3 g version 2.
  - `sg-insomnia`: Gui Pi Tang, signed after the discussion with the senior physician.
  The interventions `rx-*`, `dispense*` and the records `dispensary-query` and `dispensing-record` are gone, and so
  are the gates on an intercepted supply: the learner can no longer supply, and the dispensary never supplies a queried
  version.

## 3. Evidence with source, time and quality — done for results, findings and tongue pictures

- **Before.** The kiosk photo, the recapture and direct inspection were three items whose source and quality were
  prose, plus `extensions.tcmcraft.evidence`, which the engine ignored. Results had no images.
- **Engine.** Optional `provenance` on results, exam findings and their branches — source (`direct-observation`,
  `patient-captured`, `clinician-captured`, `clinician-description`, `device-measurement`, `agent-interpretation`,
  `published-record`), who captured it, when, a quality check (passed, failed or not checked, with reasons) and its
  basis. A `picture` drawn by the engine from structured data (a tongue: body colour and shape, coating colour,
  thickness, texture and distribution, the light, the colour card, the focus), always labelled as drawn, never as the
  patient's photograph; tools return it as an image to models that can see. A tongue-capture study profile whose model
  reads the session (changes, stains) and the capture conditions (docs/STUDIES.md §8).
- **Pack.** The kiosk photo is patient-captured with its failed check (no colour card, warm light, motion blur) and a
  picture of the stained coating under warm light; the recaptures are clinician-captured with the check passed;
  direct inspections are direct observations with their pictures; the insomnia questionnaire is self-report not yet
  checked, the sleep diary her own, the senior's note a clinician's description from the questionnaire alone, and the
  smartwatch report a consumer device measurement whose staging is not reliable. The recapture stays a record with a
  picture rather than a tongue-capture study.
- **Open.** Pulse waveforms and voice recordings as media with the same provenance.

## 4. Structured interpretations and multiple acceptable solutions — open

- **Now.** The disease and pattern assessments are single-best-answer decisions; the acceptable alternatives
  (versions, tuina, herb choices) are rubric `any` conditions; and expert disagreement lives in extension data.
- **Proposed.**
  - An `assess` action that records a hypothesis with its framework (zang-fu, bi-syndrome, six channels…),
    supporting and conflicting evidence references, and certainty.
  - Case-level `acceptableSolutions`: sets of interpretations and plans, each with the evidence that must have been
    acquired. The rubric could then score "an acceptable solution, supported by evidence the learner actually
    had", and report disagreement without changing facts.

## 5. Acupuncture as a procedure — open

- **Now.** Needling is one checklist step after consent, positioning and preparation (with the cart at the couch), and
  the needle count is one step.
- **Proposed.** A needling procedure in the PROCEDURE.md family:
  - points as anatomical landmarks on a regional body model (AcuCraft level 3);
  - needles as counted entities with identity, by analogy with SurgeryCraft's swab count (TEAM.md §4.3): inserted,
    retained, withdrawn, disposed;
  - patient feedback events during retention (deqi, pain, pre-syncope) and their responses;
  - site checks (skin integrity, bleeding risk) as prerequisites.

## 6. Longitudinal episodes — partly done

- **Done: facts that depend on what was done.** A history answer, an examination finding or a result can follow the
  record (`branches` with a `when`; the engine records which branch was told). The pack uses it where the first visit
  differs: in the back-pain reviews, his answer about side effects and the skin check behind the knee follow whether he
  was needled; in tcm-sg-insomnia-01, her answer about side effects follows whether she was needled. The supply he is
  asked about is the one on the prescription record.
- **Done: when a refused attempt was made.** `intervened` takes a `phase`: in tcm-sg-lbp-02 a tuina refused at the
  review counts as a delay of emergency care, and one refused at the first visit (before its prerequisites) does not.
- **Open.**
  - Episodes with simulated calendar time between them, and scheduled follow-up created by an act.
  - Between-episode processes, such as adherence and exposure, that produce the follow-up evidence from the
    execution record: what was actually dispensed and taken.
  - An explicit label for each outcome source (recorded, authored branch, calibrated model), as DESIGN §5.6 asks; the
    cases say it in `extensions.tcmcraft.followUpModel`.
  - "Was the transfer delayed?" in minutes needs simulated time.

## 7. Autonomous outpatient roles — done

- **Before.** The dispenser, assistant and senior physician were NPC briefs; the dispensary's query was authored, not
  raised by anyone.
- **Engine.** The care team's round extends beyond theatre: the dispensary a prescription names reviews every signed
  version on its own (the engine computes the findings) and says the outcome, and supplies the confirmed current
  version — in-world by walking to a device made for the formulation's form and working its operations. Standing tasks
  (`staffTasks`) give a colleague work that falls due on a condition: fetch a cart that provides a capability to the
  patient's side, or work a device. `cases validate` checks the staff, the carts and the devices against the
  facility, including a prescription's dispensary.
- **Pack.** Mr Lim (`dispensary.dispenser`) reviews and supplies every case's prescription at the granule dispenser;
  Siti (`treatment.assistant`) brings the acupuncture cart to the couch once the patient is lying down (`ready-cart`).
  The reference solutions record their steps where they happen, and the offline demonstration waits for them. The
  senior physician stays an NPC brief.

## 8. TCM benchmark suite — open

- **Now.** `cases verify`, the alternative paths of `tools/paths` and the offline demonstration.
- **Proposed.** `bench/tcm-v1` scenarios: the base episode and its evidence-quality, escalation and
  non-improvement variants, all kept in one case family. Hidden facts and future outcomes would be sealed from the
  agent. Reporting would follow DESIGN §8: safe task completion, critical errors, resource use, and expert ratings
  kept separate from automated scores.
