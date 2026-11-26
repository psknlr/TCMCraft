# Implementation status

How the design ([DESIGN.md](DESIGN.md)) is realised in this repository, what each part maps to in ClinicalCraft today,
and what is still open. Engine work the design needs, and that belongs in ClinicalCraft rather than in this content
pack, is in [ENGINE_EXTENSIONS.md](ENGINE_EXTENSIONS.md).

Engine revision written and checked against: the ClinicalCraft revision in `tools/clinicalcraft.rev` (content 0.3.0:
`ee677ad`, on ClinicalCraft branch `claude/inspiring-davinci-0hvmwi`, which carries the engine extensions the pack
now uses).

## Roadmap

| Phase (DESIGN §10) | Status | What exists |
|---|---|---|
| **1. A single longitudinal encounter** | **Built and passing on the engine; awaiting the in-world walk-through and clinical review** | Case `tcm-sg-lbp-01` (three phases, 39 history items, 17 examinations, 5 investigations and records, 20 interventions, a prescription record with 15 products and 3 formulations, a standing task for the clinic assistant, 5 decisions, 17 deterministic rubric items and 2 examiner-judged, 5 safety gates, a 92-step reference path, a 45-utterance matcher corpus); the fictional clinic `tcm-sg-clinic` (3 room templates, 10 equipment types); offline checks and CI against the pinned engine |
| 2. 12-case prototype | **In progress: 7 of 12; every synthetic case built** ([PHASE2.md](PHASE2.md)) | Family `sg-lbp` with four reviews of one first visit: `tcm-sg-lbp-01` (review A: adherence and exposure), `tcm-sg-lbp-02` (review B: suspected cauda equina syndrome → transfer), `tcm-sg-lbp-03` (review C: label ≠ prescription), `tcm-sg-lbp-04` (review D: cold-damp turned damp-heat → prescription version 3). Family `sg-insomnia`: `tcm-sg-insomnia-01` (review A: the senior's differing view resolved by evidence; iron spaced from tea and herbs) and `tcm-sg-insomnia-02` (review B: a smartwatch against the sleep diary; zolpidem taken with calming herbs). Family `sg-gi`: `tcm-sg-gi-01` (the dispensary objects to liquorice with a thiazide; a hidden liquorice source at review). Cases 8–12 (CMCR adaptations) wait on the permission basis for the source reports. Content version 0.2.0 answers the audit of 12 November 2026 ([AUDIT_2026-11-12.md](AUDIT_2026-11-12.md)); 0.3.0 adopts the engine extensions ([ENGINE_EXTENSIONS.md](ENGINE_EXTENSIONS.md)): prescriptions as versioned records reviewed and supplied by the dispensary on its own, TCM capabilities and dispensing devices, evidence with a source and drawn tongue pictures, the assistant's standing task, and review facts that follow what was done. The case-family builder, family consistency checks and failure conditions are machine-checked (`tools/paths/*.json` `expect`). |
| 3. 60-case engineering pilot | Not started | — |
| 4. Formal benchmark | Not started | — |
| 5. Specialised capabilities | Not started | — |

**Phase 1 acceptance criterion** — "every meaningful action is reflected correctly in the event log and final
state". What has been shown and what has not:

- **Shown offline.** `tools/pack_check.py` replays each reference path and its alternative paths (86 in all) through a
  port of the reducer's rules, the prescription record and the staff's standing tasks included. Every step is accepted where it should be, every intercepted step is recorded as invalid, the
  phases open when they should, every objective and decision completes, and the scores and safety verdicts come out
  as the README tables say.
  - Port fidelity: it reproduces upstream's 100 % on all 20 built-in CMCR cases, and its matcher agrees with
    ClinicalCraft on all 1,579 built-in test utterances.
- **Shown on the engine.** ClinicalCraft at the pinned revision ran in CI (`tools/check.sh` from
  `.github/workflows/check.yml`):
  - `cases validate --strict`: 0 errors, 0 warnings.
  - `cases verify`: every case's reference path at 100 %, with every objective, decision and corpus utterance.
  - The offline demonstration (`exec --autopilot`), in standard and in embodied mode: every case finished and
    completed, every objective met, 100 %. Embodied mode was added after the audit of 12 November 2026
    (docs/AUDIT_2026-11-12.md), which found that the back-pain cases could not document the acupuncture session at
    the bedside.
  - `facilities validate --all`: every file valid. The warnings left say that built-in outpatient cases needing labs
    or imaging cannot be completed in this TCM clinic, and that this case cannot be completed in `clinic-v4`. Both
    are expected: the web does not offer a facility that cannot complete a case.
- **Not yet shown.** The in-world walk-through in the web client, and a model-driven (non-offline) run.

## Design element → implementation

| Design element | In this pack | Mechanism in ClinicalCraft |
|---|---|---|
| Fictional Singapore outpatient TCM centre (§2.1) | `content/facilities/tcm-sg-clinic.json`: waiting hall with registration and an intake kiosk, three consulting rooms (one for reviews), an acupuncture and tuina room, an herbal dispensary with a restricted dispensing area, a store, a bus stop | Facility composed of room templates (`instances`), access zones, staff positions |
| English and Mandarin (§2.1) | Every learner-facing string in zh-CN and en; the patient prefers Mandarin; reception can arrange Malay or Tamil interpretation | `LocalizedText`, `locales: ["zh-CN", "en"]` |
| SGD scenario costs (§2.1) | Fictional fees in the receptionist's brief | NPC knowledge (no structured cost model) |
| Separate professional roles (§2.1, §6) | TCM physician (learner), senior physician (attending), clinic assistant (nurse), TCM dispenser (pharmacist), polyclinic family physician (consultant), reception. The dispenser reviews and supplies on his own; the assistant brings the acupuncture cart | NPC briefs with `corrections`; `scope: "medical"` for consent, prescribing, needling and tuina; the dispensary's own round (prescriptions) and standing tasks (`staffTasks`) |
| Consent, records, referral (§2.2) | `explain-consent` (evidence and guideline disagreement stated), `acu-document`, `gp-letter`; examiner-judged communication items | Interventions, rubric `judgeGuidance` |
| Local environment (§2.3) | Air-conditioned workplace, rainy days and humidity are history facts that bear on the pattern | Case facts |
| Verifiable execution (§3 C1) | Prescription version 1 → the dispensary's review and query → version 2 (two acceptable forms) → the dispensary's supply of the current confirmed version at the granule dispenser → counselling → recorded use (the supply on the record, sachet count) | The prescription record (`prescriptions`: versions, computed review findings, supplies, refusals, deviations), device operations, `checklist` steps, safety gates |
| Active multimodal evidence (§3 C2, §5.1) | Kiosk photo (patient-captured, failed check: warm light, no colour card, motion blur; kopi-stained) vs. recapture at the tongue-imaging station (check passed) vs. direct inspection after rinsing, each with a drawn tongue picture | `provenance` and `picture` on results and findings; record review vs. bedside study (needs `tongue-imaging`) vs. examination finding; decision `d-evidence` opens when the photo is read |
| Multiple defensible pathways (§3 C3, §8.2) | Two acceptable formulations for version 2 (`v2-substitute`, `v2-omit`), optional tuina, either choice on the blood-activating herbs; `extensions.tcmcraft.acceptablePathways`, `unacceptable`, `expertDisagreement` | Rubric conditions with `any`; a `multiple` decision; extension data |
| Longitudinal reasoning from execution history (§3 C4, §5.6) | One-week review: the supply on the prescription record, session record, sachet count, adherence, adverse effects, danger signs; what he says and what is found where he was needled follow the record; `d-followup` separates adherence and exposure from a wrong assessment | Phases with `enterWhen`, phase twins (`supersedes`), `branches` that follow the record, records in the simulated timeline |
| Five layers of the patient model (§4.2) | Facts: history, examination and results. Evidence: what was asked, examined, read. Interpretations: decisions. Execution: interventions, flags and records. Longitudinal: follow-up phase items | The session state (`asked`, `examined`, `seen`, `decisions`, `interventions`, `flags`) |
| Not asked / not examined / uncertain / not recorded / absent (§4.2) | `disclosure: "specific"` (aspirin, previous faint, food before arrival), `disclosure: "unknown"` (blood tests), `examNotRecorded`, `unknowns` | Grounding rules (CASE_AUTHORING §1) |
| Explicit action contracts (§4.3) | Each act has prerequisites (`contraindicatedWhen` on checklist steps), effects (`setFlags`), destinations (`acu-position` → treatment room, lying) | Interventions; the session's single tool path |
| Version check, no duplication (§4.3) | Only the current confirmed version is supplied, once; signing and supply are idempotent by request key; `maxDoses: 1` on needling steps | The prescription record; `checklist`, `maxDoses` |
| Herb identity and product class (§5.2) | 桑寄生 vs 槲寄生 (separate monographs, look-alikes on the shelf); granules in crude-herb equivalents with the Pharmacopoeia daily ranges; stock; a CPM shelf in the dispensary (the products are fictional, and no Singapore class is claimed) | Products of the prescription record: identity, part, processing, unit, usual dose, stock, `confusedWith` |
| Herb–drug interaction (§5.2) | Aspirin with 当归 and 川芎: recorded, managed, counselled, the doctor informed; the evidence level stated as mostly theoretical | Decision `d-rx-review`, NPC knowledge |
| AcuCraft level 2 workflow (§5.3) | Suitability (skin, danger signs), consent, lying position (syncope history), the assistant brings the cart, clean-technique preparation, needling, withdrawal and count, documentation | Checklist interventions needing `acupuncture` at the bedside, a standing task, `inOrder`, safety gates |
| Tuina (§5.4) | Optional adjunct after consent, on the tuina couch | Checklist intervention needing `tuina-couch` |
| Coordination with conventional care (§5.5) | Danger-sign screen, no imaging or referral now, safety-netting; a letter to the polyclinic and heart clinic | Decisions, interventions, consultant NPC |
| Intercepted unsafe orders recorded separately (§8.1) | Refused signings (a version before the query is answered, a formula before its time) and invalid `acu-insert` attempts are kept in the record and shown as complication verdicts; unsafe acts are safety-critical verdicts that cap the score | Recorded refusals of the prescription record, invalid checklist attempts, `safetyGates` |
| Safe task completion as primary endpoint (§8.1) | All objectives complete with no safety-critical gate; critical rubric items named first in the debrief | Assessment report |

## Open items for phase 1

1. Walk the case in in-world mode (`npm run cc -- serve --cwd ../TCMCraft`) and check that the patient moves to
   the treatment couch and back, and that the dispensary zone and staff behave.
2. Clinical review by a registered TCM physician and a family physician, then set `provenance.review` honestly.
   The case README lists what is "to verify" (doses, edition and page details, Asarum and granule regulatory status).
3. Images: the tongue pictures are drawn by the engine from data; real tongue photographs (kiosk vs. standard) would
   need clear licences, and stay local-only if they come from patients.
