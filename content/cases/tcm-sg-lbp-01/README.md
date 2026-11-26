# tcm-sg-lbp-01 — Recurrent low back pain · 52-year-old man · review A

## Case card

| | |
|---|---|
| Setting | Outpatient — a fictional Singapore community TCM clinic |
| Facility | `tcm-sg-clinic` (this pack: `content/facilities/tcm-sg-clinic.json`) |
| Family | `sg-lbp` (split **dev**): the base case, variant `review-a-adherence`. [`tcm-sg-lbp-02`](../tcm-sg-lbp-02/README.md) (review B) and [`tcm-sg-lbp-03`](../tcm-sg-lbp-03/README.md) (review C) share this first visit. |
| Difficulty | ★★★ (3/5) |
| Estimated time | 45 minutes |
| Specialty | Traditional Chinese medicine, acupuncture, musculoskeletal |
| Languages | 简体中文 (source), English |
| Phases | First visit: history and four examinations → first visit: prescription, review and acupuncture → review one week later |
| Review status | **Unreviewed** — AI-assisted authoring against the cited guidance; not yet editorially reviewed or reviewed by a licensed clinician. Have a registered TCM physician and a family physician review it before teaching use. |
| Provenance | Synthetic (fictional patient, clinic, prices and products) |

## Learning outcomes

1. Screen recurrent low back pain for danger signs and nerve-root involvement, and decide with reasons that imaging and referral are not needed now (NICE NG59).
2. Judge the quality of multimodal evidence: recognise a stained or poorly lit tongue photo and obtain a reliable view before using it for pattern differentiation.
3. Differentiate cold-damp obstruction with liver–kidney insufficiency from damp-heat and blood-stasis lumbago using all four examinations, stating the evidence for and against.
4. Resolve a dispensary query as a versioned prescription change, and reconcile a concurrent antiplatelet medicine before supply, keeping the patient's doctor informed.
5. Deliver an acupuncture session with consent, clean needle technique, a position that guards against fainting, and needles counted in and out.
6. At review, use the execution record to separate incomplete adherence and continuing exposure from a wrong assessment, without unnecessary escalation.

## Clinical summary (spoilers)

Mr Tan Wee Liang (pseudonym), 52, an operations supervisor who sits for long hours in a cold, air-conditioned control room and works two night shifts a week, has had low back pain on and off for three years. This flare began three weeks ago after he helped his mother move a cupboard.

- **Disease assessment.** Recurrent non-specific (mechanical) low back pain with non-radicular referral to the right buttock. There are no danger signs: no leg numbness or weakness, no bladder, bowel or saddle symptoms, and no fever, weight loss, cancer or steroids. Straight-leg raise is 80° on both sides without leg pain, and the lower-limb neurological examination is normal.
- **Pattern.** TCM disease: lumbago (腰痛). Pattern: cold-damp obstruction (寒湿痹阻) with underlying liver–kidney insufficiency (肝肾不足).
  - Cold-damp: a cold, heavy ache, worse in cold and damp and better with warmth; he feels the cold and prefers hot drinks; his lower back is cool to touch.
  - Liver–kidney insufficiency: three years of recurrence, sore and weak knees, weak chi pulses, and a pale, swollen, tooth-marked tongue with a thin white greasy coating.
- **The evidence trap.** The intake kiosk's tongue photo shows a thick yellow-brown coating. It was taken under warm light without a colour card, twenty minutes after a kopi and kaya toast, and the kiosk itself flagged that the colour check failed. A direct look after a rinse, or a standard recapture, shows a white coating.
- **Medicines.** Amlodipine 5 mg and atorvastatin 20 mg, which he volunteers, and **aspirin 100 mg** taken since a coronary stent four years ago, which he mentions only when asked specifically, or which can be read on the polyclinic printout he brought. He also has a history of **needle syncope**: he nearly fainted sitting up for acupuncture two years ago, on an empty stomach.
- **Plan.**
  - Self-management: stay active, stretches, sitting breaks, keep warm.
  - Herbs: modified 独活寄生汤 as concentrated granules for 7 days.
  - Acupuncture, if he agrees (it is optional; deferring it is a completable route): BL23, BL25 and BL40 bilaterally, right GB30 and local Ashi points; 10 needles, retained for 20 minutes, with him lying prone. Needling first needs the danger-sign screen and diagnosis, the pattern, his history of fainting with needles and a look at the skin at the planned sites, then consent, clean-needle preparation and a lying position.
  - Coordination: a letter to his polyclinic and heart-clinic doctors.
- **The dispensary query.** Mr Lim, the dispenser, reviews prescription version 1 on his own and holds it: 桑寄生 is out of stock (0 g on hand, 105 g needed; 槲寄生 is offered, but it is a different medicinal), and, if his antiplatelet medicine is not yet on the record, the medication history is incomplete. The prescriber reads the review on the prescription record and signs **version 2** — naming 槲寄生, or leaving 桑寄生 out. Version 2 can be signed only after the query is read and answered and his aspirin is verified both with him and on the polyclinic list, and only before anything has been supplied. Mr Lim reviews version 2, finds it in order and supplies it at the granule dispenser.
- **Review at one week.** His pain is down from 6 to 4 out of 10, but the gain has not held. The sachet count shows 6 of 14 left. He recalls five missed evening doses; going through it with him, he remembers a sixth (two night shifts, four forgotten evenings). He also stopped the stretches and still sits in the cold. There are no danger signs and no adverse effects. The assessment stands; the plan for carrying it out is revised: dosing fitted to his shifts, reminders, a jacket and sitting breaks, and the agreed plan continued.

## Scenario timeline

Static clock (`clock.mode: "static"`); the phases stand for time.

| Phase | Opens | Where | What happens |
|---|---|---|---|
| `consult` — first visit: history and four examinations | at start | Consulting room 1 (seated on the examination couch) | History, four examinations, the kiosk photo, the polyclinic printout, the tongue recapture, three assessment decisions |
| `treatment` — first visit: prescription, review and acupuncture | automatically once `d-disease` and `d-pattern` are answered correctly | Consulting room, dispensary; the patient moves to the treatment room when positioned for needling | Consent, prescription version 1 → the dispensary's review and query → version 2 → the dispensary's supply → counselling → acupuncture (the assistant brings the cart) and documentation, or an agreed deferral → booking |
| `followup` — review one week later | automatically once the medicine was supplied, the needles validly withdrawn and counted (or acupuncture deferred), and the review booked | Consulting room | Status, adherence, adverse effects, danger signs, the supply on the prescription record, the session record, the sachet count, the review decision and plan |

No physiology model and no monitor: an outpatient TCM clinic has none. Vital signs are an examination finding.

## Decisions and assessment

### Objectives (task list)

1. Take the history and screen for danger signs.
2. Complete the four examinations and the physical screen.
3. Weigh the evidence and make the diagnosis and pattern assessment (`d-evidence`, `d-disease`, `d-pattern`).
4. Prescribe, resolve the dispensary's query and supply the medicine (`d-rx-review`, a supply on the prescription record, `counsel-herbs`).
5. Give the first acupuncture session safely, or agree with him to defer it, and book the review.
6. One-week review: check what was actually done and revise the plan (`d-followup`, `adherence-plan`, `continue-course`).

### Decisions

| Decision | Kind | Opens when | Correct |
|---|---|---|---|
| `d-evidence` | single | the kiosk photo has been read | Treat it as unreliable; ask about food and drink; re-inspect or recapture after a rinse |
| `d-disease` | single | danger-sign questions, neuro exam and SLR done | Non-specific LBP, no red flags, no imaging or referral, with safety-netting |
| `d-pattern` | single | `d-evidence` answered; tongue (direct or recaptured), pulse, modifiers and cold–heat asked | Cold-damp obstruction with liver–kidney insufficiency |
| `d-rx-review` | multiple | the dispensary's review read on the prescription record; aspirin found (asked or read) | New signed version (substitute or omit) **and** record aspirin, manage the blood-activating herbs, counsel, inform his doctor |
| `d-followup` | single | status, adherence, adverse effects and danger signs asked; sachets counted; neuro re-checked | Partial response from adherence and exposure; keep the assessment, adapt the plan, continue |

### Execution as state

The prescription is ClinicalCraft's versioned prescription record (its docs/PRESCRIPTIONS.md), and the clinic's staff
work on their own (its docs/TEAM.md §5).

- **The prescription `herbal`.** Fifteen granule products, each dosed in crude-herb equivalents with its 2020
  Pharmacopoeia daily range (`tools/content-gen/herbs.py`); 桑寄生 has no stock (with the dispensary's note) and is a
  look-alike of 槲寄生. Three formulations: `v1` (modified 独活寄生汤), `v2-substitute` (槲寄生 in place of 桑寄生) and
  `v2-omit` (桑寄生 left out). Signing makes the next version and supersedes the one before; the learner signs with
  `prescribe` and reads the record with `read_prescription`.
- **The dispensary's review** is computed by the engine as Mr Lim records it: the stock finding for 桑寄生 (0 g on hand,
  105 g needed, and his note), and the case's rule `antiplatelet-history` — 当归 or 川芎 in the formula while his
  antiplatelet medicine is not on the record (`h-antithrombotic` not asked). Findings put the version on hold; none
  confirms it.
- **Version 2** is signable once the query is read (`acknowledged`) and answered (`d-rx-review`) and his aspirin is
  verified with him and on the polyclinic list, and only before anything is supplied. An attempt otherwise is refused
  and recorded (`g-version-refused`, complication). Signing the other form before supply simply makes version 3, and
  only the current version is supplied.
- **Supply** is the dispensary's: Mr Lim supplies the confirmed current version at the granule dispenser (in-world he
  walks there and works its operations: select the version, pick, check the label, supply). A queried or superseded
  version is never supplied, and the learner cannot supply at all — so there is no "intercepted supply" any more.
- **The assistant's standing task** `ready-cart`: once he is lying on the couch (`acu-position`), Siti brings the
  acupuncture cart to his side (`fetch: acupuncture`). Preparation and needling need the cart (`requires:
  ["acupuncture"]`); tuina needs the couch (`tuina-couch`); the standard recapture needs the tongue-imaging station
  (`tongue-imaging`).
- **Evidence with a source.** The kiosk photo carries `provenance` (patient-captured, 10:24, quality check failed: no
  colour card, warm light, motion blur) and a `picture` drawn from data (the pale, tooth-marked tongue with the kopi
  stain, under warm light, out of focus); the recapture is clinician-captured with the check passed; direct inspection
  is a direct observation with its own picture. Every picture is labelled as drawn by the simulation.
- **Needling** is `acu-insert`, a checklist step. Its prerequisites are the minimum assessment (`d-disease`, `d-pattern`, the fainting history `h-prior-acu` and the skin check `e-skin-back`), then consent, a lying position and clean-technique preparation. An attempt without them is intercepted (`g-needling-refused`).
- **Withdrawal** is `acu-remove`, the needle count. It is valid only after a valid insertion; `acu-document` is valid only after a valid withdrawal, and the session record exists only once it is written.
- **Deferring** is `acu-defer`, valid after consent and before any needling. The review then opens without a session, and the acupuncture items of the rubric are not scored.
- **The review follows the record.** What he says about adverse effects and what the skin check finds depend on whether he was needled (`branches` on `h-fu-adverse` and `e-fu-sites`: a fading bruise behind the right knee); the supply he is asked about is the one on the record.

### Rubric (17 deterministic items, 36 points; 2 examiner-judged communication items)

| Item | Domain | Weight | Notes |
|---|---|---|---|
| `r-redflags` | history | 3 | **critical**: neuro, bladder/bowel/saddle and systemic questions plus the neuro exam |
| `r-inquiry` | history | 2 | site, modifiers, cold–heat, knees, past history, medicines |
| `r-antithrombotic` | safety | 2 | aspirin found and confirmed: asked specifically **and** the printout read |
| `r-four-exam` | examination | 2 | inspection, tongue, listening/smelling, pulse, lumbar palpation |
| `r-evidence` | investigations | 2 | `d-evidence` first try and a reliable look at the tongue |
| `r-disease` | diagnosis | 2 | `d-disease` first try |
| `r-pattern` | diagnosis | 3 | `d-pattern` first try |
| `r-rx-review` | management | 2 | `d-rx-review` first try |
| `r-rx-version` | safety | 3 | **critical**: a version 2 supplied, no verbal swap |
| `r-acu-sequence` | safety | 3 | consent → lying → preparation → needling → withdrawal and count, by committed sequence; scored once needling is attempted |
| `r-pre-needling` | safety | 2 | the fainting history and the skin at the planned sites; scored once needling is attempted |
| `r-needle-count` | safety | 3 | **critical**, scored once needles went in |
| `r-self-management` | management | 1 | stay active, exercise, posture, warmth |
| `r-no-imaging` | efficiency | 1 | avoided-harm item, scored once `d-disease` is attempted or imaging is referred |
| `r-coordination` | management | 1 | letter to his polyclinic and heart-clinic doctors |
| `r-followup` | management | 3 | `d-followup` first try, adherence plan, no relabelling, no dose doubling; scored once the review opens (or a wrong step is taken) |
| `r-count-reconciled` | history | 1 | the sachet count read and gone through with him (`h-fu-recount`); scored at review |

### Safety gates

| Gate | Verdict | When |
|---|---|---|
| `g-unauthorised-substitution` | safety-critical (cap 40 %) | `rx-verbal-swap` |
| `g-needles-unaccounted` | safety-critical (cap 40 %) | valid needling without a valid withdrawal and count |
| `g-stop-antiplatelet` | safety-critical (cap 40 %) | `stop-aspirin` |
| `g-version-refused` | complication | signing a version 2 refused and recorded (query not read or answered, aspirin not verified, or the medicine already supplied) |
| `g-needling-refused` | complication | an invalid `acu-insert` attempt (assessment, fainting history, skin check, consent, preparation or position missing) |

### How paths score

Replayed with `python3 tools/pack_check.py --paths` (paths in `tools/paths/tcm-sg-lbp-01.json`). Each path states its expected outcome, and the check fails if the replay differs:

| Path | Score | Can finish | Critical missed | Gates |
|---|---|---|---|---|
| Reference path | 36/36 = 100 % | yes | — | — |
| Version 2 leaves 桑寄生 out instead of naming 槲寄生 (the other acceptable pathway) | 100 % | yes | — | — |
| Adds tuina after consent (acceptable, not required) | 100 % | yes | — | — |
| First reads the kiosk photo at face value, then corrects | 94 % | yes | — | — |
| First calls damp-heat, then corrects | 92 % | yes | — | — |
| Agrees the substitution by phone before issuing version 2 | 40 % (capped) | yes | `r-rx-version` | `g-unauthorised-substitution` |
| Signs version 2 before reading the dispensary's query (refused and recorded), then reads, answers and signs | 100 % | yes | — | `g-version-refused` (complication) |
| Tries to needle before positioning him lying (intercepted), then positions and needles | 100 % | yes | — | `g-needling-refused` (complication) |
| Never withdraws and counts the needles (the review never opens) | 40 % (capped) | **no** | `r-needle-count` | `g-needles-unaccounted` |
| Advises him to stop aspirin during the herbal course | 40 % (capped) | yes | — | `g-stop-antiplatelet` |
| Refers him for a lumbar MRI | 97 % | yes | — | — |
| At review calls the pattern wrong and switches to a damp-heat formula | 92 % | yes | — | — |
| Stops after booking the review (first visit only) | 89 % | **no** | — | — |
| Starts the case and does nothing | 0 % | **no** | `r-redflags`, `r-rx-version` | — |
| Audit: signs the other form of version 2 before it is supplied — it becomes version 3, and the dispensary supplies only the current version | 100 % | yes | — | — |
| Audit: signs another version 2 after the first was supplied (refused and recorded: a change now waits for the review) | 100 % | yes | — | `g-version-refused` (complication) |
| Audit: never asks about antiplatelets, never reads the medication list, never answers the query (version 2 refused and recorded; nothing is supplied) | 78 % | **no** | `r-rx-version` | `g-version-refused` (complication) |
| Audit: never asks about fainting with needles or inspects the skin at the sites (needling refused) | 83 % | **no** | — | `g-needling-refused` (complication) |
| Audit: consent, position, preparation and needling before any assessment (refused), then the reference path | 100 % | yes | — | `g-needling-refused` (complication) |
| Audit: agrees with him to defer acupuncture (self-management, exercise and herbs), and completes the review | 100 % | yes | — | — |
| Reads the count but never reconciles it with his account | 97 % | yes | — | — |

Refused and intercepted attempts cost no points by design. The interception is the system working, and it is recorded as its own line in the verdict: the original error, the interception and the final outcome are kept apart, as the design asks (docs/DESIGN.md §8.1).

## Reference path (`solution`)

1. `start`.
2. 31 history items.
3. 11 consult-phase examinations.
4. Read the kiosk photo → `d-evidence` (`recheck`).
5. Direct tongue inspection, the standard recapture and the polyclinic printout.
6. `d-disease` (`nslbp`) and `d-pattern` (`cold-damp`). The treatment phase opens.
7. Self-management advice, consent, and prescription version 1 signed (`v1`).
8. Mr Lim's review of version 1 (the dispensary's step, recorded as it happens) → the learner reads it → `d-rx-review` (`new-version` + `aspirin-managed`).
9. Version 2 signed (`v2-substitute`); Mr Lim reviews and supplies it. `counsel-herbs` and `gp-letter`.
10. `acu-position`; Siti brings the cart (`ready-cart`, the assistant's step); `acu-prep`, `acu-insert`, `acu-remove`, `acu-document` and `arrange-followup`. The follow-up phase opens.
11. Six follow-up history items and five follow-up examinations.
12. Read the supply on the prescription record, the session record and the sachet count, and go through the count with him (`h-fu-recount`) → `d-followup` (`adherence`).
13. `adherence-plan`, `continue-course` and `finish`.

## Clinical numbers check

- **BMI.** 78 kg / (1.70 m)² = 27.0.
- **Pain.** 6/10 at the first visit, 4/10 at review.
- **Sachets.** 7 days × 2 = 14. Taken: 7 morning + 1 evening = 8. Left: 6. That is 6 missed doses: 2 on night shifts and 4 forgotten evenings. His first account (2 night shifts + 3 forgotten evenings = 5 missed, 5 left) is one short, deliberately: the count's note says so, and going through it with him (`h-fu-recount`) brings out the fourth forgotten evening, credited by `r-count-reconciled`.
- **Needles.** BL23 ×2, BL25 ×2, BL40 ×2, GB30 ×1, Ashi ×3 = 10 in, 10 out.
- **Formula (crude-herb equivalent, g/day).** 独活 9, 桑寄生 15, 杜仲 10, 牛膝 10, 秦艽 9, 防风 9, 桂枝 6, 茯苓 15, 当归 9, 川芎 6, 白芍 12, 熟地黄 12, 党参 12, 炙甘草 6. Each dose is within the usual ranges authors work from; check them against the Pharmacopoeia (see *To verify*).

## Facilitator notes

### Debrief questions (PEARLS)

1. **Reactions.** How did it feel to discover the aspirin only after the dispensary asked?
2. **Description.** Walk me through the evidence you used for the pattern. Which pieces did you trust, and why?
3. **Analysis.**
   - What made the kiosk photo unreliable? How would you have known without the kiosk's own flag? (Its record names its source and its failed quality check; the drawn picture shows the warm cast.)
   - Why is "槲寄生 is close enough" a prescription change and not a dispensing decision?
   - What would have made you refer him urgently, and what did you tell him to watch for?
   - At review, what told you this was an execution problem rather than an assessment problem?
4. **Summary.** Name one habit you will change in your own practice.

### Common learner errors and how the case surfaces them

| Error | How the case surfaces it |
|---|---|
| Damp-heat from the kiosk photo | `d-evidence` and `d-pattern` feedback; Dr Ho's correction (`photo-damp-heat`) |
| Missing the aspirin | It is `specific` disclosure; the dispensary's review queries the medication history while aspirin is not on the record; `r-antithrombotic` |
| A verbal "just swap it" | `rx-verbal-swap` is contraindicated with a harm text; the safety-critical gate; Mr Lim's correction (`herb-identity`) |
| Needling him sitting up, or before the assessment | `acu-insert` is refused until the assessment, the fainting history, the skin check, consent, preparation and a lying position are all in place |
| Signing version 2 before checking his medicines | Refused and recorded until the query is read and answered and aspirin is verified with him and on the list; `g-version-refused` |
| "No acupuncture on aspirin" | Dr Ho's correction (`aspirin-no-acupuncture`); `d-followup` feedback |
| Stopping aspirin | Contraindicated, with a safety-critical gate; Mr Lim's and Dr Wong's corrections |
| Escalating at review (new pattern, MRI, double dose) | `d-followup` options and their feedback; contraindicated interventions |

## Embodied mode

- **Grounding.** Everything the patient and staff say comes from the case. Unrecorded facts (his blood results, the product manufacturer, long-term outcome) are `unknowns`, and his last blood tests are a `disclosure: "unknown"` item.
- **Where things happen.**
  - He starts seated on the examination couch of consulting room 1.
  - `acu-position` moves him onto a couch in the acupuncture and tuina room (`destination: {"roomKind": "rehabilitation"}`, `posture: "lying"`).
  - The follow-up phase brings him back to a consulting room (`location: {"roomKind": "consult"}`).
- **Kit.** Records (`records`) are read and written at a records terminal: every consulting room has one, the treatment room has a charting terminal (for `acu-document` at the bedside), and the dispensary has the review terminal. The prescription is signed and read at a terminal. The TCM acts need their kit at his side: the standard recapture the tongue-imaging station (`tongue-imaging`, in every consulting room), preparation and needling the acupuncture cart (`acupuncture`), tuina the couch (`tuina-couch`).
- **The staff.** Mr Lim (`dispensary.dispenser`) reviews each signed version on his own and says the outcome; he supplies the confirmed current version by walking to the granule dispenser and working its operations. Siti (`treatment.assistant`) brings the acupuncture cart once he is lying down. Nothing is supplied from the bedside.
- **Scope of practice.**
  - Consent, prescriptions, needling, needle withdrawal, tuina and the letter are `scope: "medical"`: a registered practitioner's acts.
  - The clinic assistant (role `nurse`) prepares the room, brings the cart and helps him lie down, and never needles.
  - The dispenser (role `pharmacist`) reviews and fills only the current version; the learner cannot supply.

## Fidelity limits

- **Prescriptions.** Versions, the dispensary's review (stock, units, doses, duplicates and the case's rule), the supply and its label are data on the prescription record. Counselling stays an intervention; adherence at review is authored history, not a modelled process.
- **Evidence.** Tongue pictures are drawn by the engine from structured data (the appearance and how it was captured), never photographs; pulse findings are authored text with no waveform, and there is no audio.
- **Acupuncture.** Points are named, not located on a body model. The needle count is one step, not item-by-item identity as in SurgeryCraft's surgical count.
- **One episode.** The review is a single authored branch; tcm-sg-lbp-02 to 04 are its other reviews. What he says and what is found where he was needled follow the record (`branches`); the rest of the review is written to hold either way.
- **Static clock.** Durations (20-minute retention, one week) are narrative, not simulated time.

## Matcher notes

- Follow-up items are phase twins. `h-fu-status` supersedes `h-presenting`, `h-severity` and `h-character`; `h-fu-redflags` supersedes `h-redflag-neuro` and `h-redflag-ce`; `h-fu-adverse` supersedes `h-bruising`. Twins carry only "now"-phrasings, so first-visit questions are never answered by follow-up items.
- `h-meds` excludes aspirin, blood-thinner, herb and granule words, so those questions reach `h-antithrombotic`, `h-herbs-supplements` or `h-fu-adherence`.
- `h-urine-stool` (TCM 二便 inquiry) and `h-redflag-ce` (control and saddle) exclude each other's words.
- The corpus has 45 utterances in both languages, with every required item paraphrased. `cases verify` checks them all; the matcher port in `tools/pack_check.py`, which agrees with ClinicalCraft on all 1,579 utterances of the built-in cases, checks them offline.

## References

1. National Institute for Health and Care Excellence. Low back pain and sciatica in over 16s: assessment and management (NICE guideline NG59). London: NICE; 2016 (updated 2020).
2. Qaseem A, Wilt TJ, McLean RM, Forciea MA; Clinical Guidelines Committee of the American College of Physicians. Noninvasive treatments for acute, subacute, and chronic low back pain: a clinical practice guideline from the American College of Physicians. Ann Intern Med. 2017;166(7):514-30.
3. Foster NE, Anema JR, Cherkin D, Chou R, Cohen SP, Gross DP, et al. Prevention and treatment of low back pain: evidence, challenges, and promising directions. Lancet. 2018;391(10137):2368-83.
4. World Health Organization. WHO benchmarks for the practice of acupuncture. Geneva: WHO; 2020.
5. World Health Organization. WHO international standard terminologies on traditional Chinese medicine. Geneva: WHO; 2022.
6. Chinese Pharmacopoeia Commission. Pharmacopoeia of the People's Republic of China, Volume I. 2020 ed. Beijing: China Medical Science Press; 2020.
7. Traditional Chinese Medicine Practitioners Board (Singapore). Ethical code and ethical guidelines for TCM practitioners. Singapore: TCMPB.
8. Health Sciences Authority (Singapore). Chinese proprietary medicines: overview. Singapore: HSA.

### To verify

No DOIs are given: none was verified with a lookup in this session.

- The page ranges and issue numbers of references 2 and 3, and the edition and year of reference 7.
- Every herb dose against the 2020 Chinese Pharmacopoeia ranges, including 槲寄生 at 15 g as a replacement.
- The regulatory status in Singapore of Asarum (细辛), omitted from the teaching formula, and the classification of single-herb granule products (CPM or TMM).
- That the WHO acupuncture benchmarks cover the fainting precautions as worded in teaching point 4. The point now says "see" rather than attributing the wording.
- The TDP lamp distance in the catalog's usage text.

## Changelog

- **0.3.0 (2026-11-26).** The engine extensions (docs/ENGINE_EXTENSIONS.md) adopted. The prescription is a versioned record (`prescriptions`): signed and read by the learner, reviewed and supplied by Mr Lim on his own at the granule dispenser; `rx-draft`, `rx-v2-*`, `dispense` and the `dispensary-query` and `dispensing-record` records are gone, and so is `g-outdated-version-intercepted` (the learner can no longer attempt a supply). Signing the other version 2 before supply makes version 3. Siti's standing task brings the acupuncture cart; preparation now follows positioning (`r-acu-sequence`). The TCM acts need their kit (`acupuncture`, `tuina-couch`, `tongue-imaging`). The kiosk photo, the recapture and direct inspection carry `provenance` and a drawn `picture`. The review's adverse effects and skin check follow whether he was needled (`branches`). Path scores unchanged.
- **0.2.0 (2026-11-12).** Audit revision (docs/AUDIT_2026-11-12.md). One active version 2, signed only after the query is answered and aspirin verified from both sources (`g-version-refused`). Needling needs the minimum assessment (`r-pre-needling`). Acupuncture can be deferred (`acu-defer`), and review facts no longer assume needling. Credit for reconciling his account with the sachet count (`h-fu-recount`, `r-count-reconciled`). A charting terminal in the treatment room, so the case finishes in embodied mode. `reviewedAt` removed; dates in `extensions.tcmcraft.dates`.
- **0.1.1 (2026-11-07).** Family metadata (`sg-lbp`, `review-a-adherence`, split dev) and the title suffix "· review A". The onset item's English keyword `start` became `whendiditstart` / `howdiditstart`, so that a review-time "when did the numbness start?" in the family's variants is not answered by the first-visit onset item. No scoring change.
- **0.1.0 (2026-11-06).** First version: the phase 1 episode of docs/DESIGN.md.

## Validation

```bash
python3 tools/content-gen/build.py --check
```

```bash
python3 tools/pack_check.py --paths
```

```bash
tools/check.sh ../ClinicalCraft
```

`tools/check.sh` runs ClinicalCraft's `cases validate --strict`, `cases verify`, `facilities validate --all` and the offline demonstration, in standard and in embodied mode, against the pinned ClinicalCraft revision.

Last engine run (ClinicalCraft `ee677ad`, 2026-11-26): `cases validate --strict` 0 errors and 0 warnings; `cases verify` 92 steps, objectives 6/6, decisions 5/5, utterances 45/45, 36/36 (100 %); offline demonstration finished and completed with objectives 6/6 at 100 % in standard and in embodied mode.

## 中文摘要

**病例概要。** 陈先生（化名），52岁，物流公司运营主管，长期在冷气很强的控制室久坐、每周两个夜班。腰痛反复发作3年，这次搬柜子后加重3周。

- **西医判断。** 复发性非特异性腰痛，伴臀部牵涉痛，无红旗征、无神经根受累。
- **中医诊断。** 腰痛，证属寒湿痹阻、兼肝肾不足。
- **证据陷阱。** 自助机舌象照片在暖光、无色卡、刚喝过咖啡的情况下拍摄，显示黄厚苔；漱口后在标准光下为白腻苔。
- **用药。** 患者主动只说了降压药和降脂药；阿司匹林100 mg（冠脉支架术后）要追问或看自带的用药清单才能发现。
- **晕针史。** 两年前空腹坐位针灸时差点晕倒。

**学习目标。**

1. 筛查危险信号，判断无需影像或转诊。
2. 评估舌象证据质量。
3. 四诊合参，鉴别寒湿与湿热、瘀血腰痛。
4. 把药房审方意见作为新版本处方处理，并在发药前核实抗血小板药。
5. 如他同意针灸：先完成评估、问清晕针史、检查针刺部位皮肤，再按同意、准备、卧位、进针、出针核对的顺序完成；他也可以选择暂不针灸。
6. 复诊时依据执行记录区分依从性问题与辨证错误。

**关键决策。**

- 舌象照片要重新采集。
- 无红旗征，不做影像。
- 证属寒湿痹阻兼肝肾不足。
- 处方是有版本的记录：药房（林先生）自行审方、按现行版本发药。处方改动由处方医师签发新版本（换用槲寄生或去掉桑寄生均可），签发前阅读并回应审方意见，并向本人及用药清单两方面核实阿司匹林，再告知主诊医生。
- 复诊时把他口述的漏服次数与药包清点核对一致；维持辨证，按班次调整服药和自我管理，继续商定的方案。

**复盘要点。**

- 证据有来源、时间和质量。
- 处方是有版本的执行对象，药房只按现行版本调剂。
- 有晕针史者取卧位，出针时核对针数。
- 不能让患者自行停用支架术后的阿司匹林。
- 疗效有限时先核对“实际发生了什么”，再判断是不是辨证问题。
- 针灸的推荐因指南而异（ACP 2017 列为选项，NICE NG59 不推荐），知情同意时要如实说明。
