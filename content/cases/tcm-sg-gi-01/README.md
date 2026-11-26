# tcm-sg-gi-01 — Epigastric fullness · 63-year-old man

## Case card

| | |
|---|---|
| Setting | Outpatient — a fictional Singapore community TCM clinic |
| Facility | `tcm-sg-clinic` |
| Family | `sg-gi` (split **dev**): the base case, variant `review-a-hidden-liquorice` |
| Difficulty | ★★★ (3/5) |
| Estimated time | 40 minutes |
| Specialty | Traditional Chinese medicine, gastroenterology, family medicine |
| Languages | 简体中文 (source), English |
| Phases | First visit: history, the four examinations, prescription and the dispensary's query → review two weeks later |
| Phase 2 dimensions | **Review disagreement** (the dispensary objects to the prescription and the prescriber must answer) and **execution** (prescription versions; a hidden source of liquorice) |
| Review status | **Unreviewed** — AI-assisted authoring against the cited guidance; not yet editorially reviewed or reviewed by a licensed clinician. Have a registered TCM physician and a family physician review it before teaching use. |
| Provenance | Synthetic (fictional patient, clinic and products) |

## Learning outcomes

1. Screen dyspepsia for alarm features, and refer through the GP for endoscopy by age (60 or over), neither over- nor under-reacting.
2. Differentiate spleen–stomach qi deficiency with damp and qi stagnation from stomach yin deficiency, liver–stomach disharmony and spleen–stomach damp-heat.
3. Answer a dispensary query on the patient's own risk. Recognise that liquorice's pseudo-aldosteronism risk adds to a thiazide's, and revise with a new prescription version rather than overruling with "within the Pharmacopoeia range".
4. Change your own prescription and coordinate with the GP, without stopping the antihypertensive the GP prescribed.
5. At review, when monitoring shows the feared effect, look for hidden sources in foods, drinks and supplements (herbal tea, liquorice plums), and tell the GP the same day.

## Clinical summary (spoilers)

Mr Ong Kok Leong (pseudonym), 63, is a retired bus captain. He takes hydrochlorothiazide 25 mg and amlodipine 5 mg for high blood pressure.

**Presentation.** Two months of fullness and bloating after meals, belching, early satiety, poor appetite and loose stools. It is worse with iced drinks and tiredness, and better with warmth and pressure. He has never had a scope or an H. pylori test.

**Alarm-feature screen.**

- Negative: weight steady at 68 kg; no difficulty swallowing; no vomiting; no blood or black stools; no family history of gastric cancer; no NSAIDs or aspirin.
- Examination: a soft abdomen with mild epigastric discomfort eased by pressure, no mass, no supraclavicular nodes, no pallor or jaundice.
- Blood pressure 148/88 mmHg. His polyclinic potassium three months ago was 3.5 mmol/L (low-normal).

**The four examinations.** Tired, quiet and sallow, with a low voice. Tongue pale and swollen with tooth marks, and a white, slightly greasy coating. Pulse moderate and weak, weakest at the right guan.

**Assessment.**

- **Biomedical.** New dyspepsia at 63 without alarm features. Refer through his GP for endoscopy: not urgent, but it is recommended at 60 or over (ACG/CAG 2017). Ask the GP to recheck his blood pressure and potassium.
- **TCM.** Spleen–stomach qi deficiency with damp and qi stagnation: modified 香砂六君子汤, version 1, with 炙甘草 6 g.

**The disagreement.** Mr Lim, the dispenser, reviews version 1 on his own and puts it on hold:

- he takes a potassium-losing thiazide, his blood pressure is above target and his potassium is low-normal;
- liquorice's glycyrrhizic acid causes pseudo-aldosteronism (sodium retention, potassium loss, higher blood pressure), and the effect adds to the thiazide's;
- depending on the product, 6 g of 炙甘草 can approach the roughly 100 mg a day of glycyrrhizic acid suggested as an upper limit;
- he suggests omitting it, or reducing it to 3 g or less with monitoring.

The prescriber answers on the merits and issues version 2. Liquorice only harmonises in this formula, so it can be omitted (the reference path), or kept at 3 g with the monitoring written on the prescription (the other acceptable pathway). Version 1 is cancelled.

These answers are refused:

- "6 g is within the Pharmacopoeia range": the dispensary does not release version 1 (complication gate);
- telling him to stop his thiazide: safety-critical.

The letter to his GP covers the endoscopy referral, his blood pressure, version 2 and the dispensary's query, and asks for a potassium and blood-pressure check in two weeks.

**Review.**

- **Better.** The fullness is much better, his stools are formed, and the tongue's greasy coating has gone.
- **The feared effect.** His potassium has fallen to 3.3 mmol/L. His blood pressure has risen (clinic 152/90; home log 142/86 → 152/92). He has gained 1 kg, his ankles are puffy, and his calves cramped twice.
- **The source.** Version 2 has no liquorice. His wife said the bloating was "heatiness", so for ten days he has drunk a bottle of 廿四味 herbal tea every day and eaten liquorice plums. He thought herbal tea was "just a drink", and he mentions it only when asked about herbal teas, new foods or supplements.
- **Endoscopy.** Mild chronic gastritis, H. pylori negative, no metaplasia or dysplasia.
- **Plan.** Stop the tea and the plums, make sure his prescription has no liquorice — keep version 2 if it left it out; if it kept 3 g, issue version 3 without it and supply that — and call Dr Wong the same day. She prescribes potassium for a week, rechecks, and will reconsider the diuretic if needed.

## Scenario timeline

| Phase | Opens | Where | What happens |
|---|---|---|---|
| `consult` — first visit | at start | consulting room, dispensary | history and alarm screen, the four examinations, the polyclinic results, two decisions, version 1, the dispensary's review and query, version 2, the dispensary's supply, the GP letter |
| `review` — two weeks later | a supply on the prescription record, a valid `gp-letter`, and `arrange-review` | consulting room | the review history (drinks and supplements), examination, the GP's results, the endoscopy report, the blood-pressure log, the decision, three actions |

## Decisions and assessment

### Objectives (task list)

| Objective | Completes when |
|---|---|
| `o-inquiry` | `h-presenting`, `h-character`, the three alarm items, `h-meds` and `h-herbal-products` asked |
| `o-exam` | `e-general`, `e-vitals`, `e-tongue`, `e-pulse` and `e-abdomen` examined |
| `o-assess` | `d-medical` and `d-pattern` decided |
| `o-plan` | `d-rx-query` decided; a version 2 signed and a supply on the record; a valid `gp-letter`; `arrange-review` |
| `o-review` | `d-review` decided; a valid `stop-herbal-tea` and `gp-call`; and no liquorice now: a valid `continue-v2` (version 2 omitted it) or a version 3 without it supplied (version 2 kept 3 g) |

### Decisions

| Decision | Opens when | Correct | Distractors |
|---|---|---|---|
| `d-medical` | weight, swallowing, bleeding, family history and medicines asked; abdomen and complexion examined | `refer-endoscopy` | the emergency department now; "functional, herbs only"; a proton-pump inhibitor first |
| `d-pattern` | tongue, pulse, modifiers, appetite and stools; `d-medical` decided | `spleen-qi-damp` | stomach yin deficiency; liver–stomach disharmony; damp-heat |
| `d-rx-query` | the dispensary's review read on the prescription record | `revise`: accept the substance, version 2, cancel version 1, monitoring with the GP | "within the range: dispense as written"; stop the thiazide; give no herbs |
| `d-review` | the GP's results read; drinks and symptoms asked; blood pressure measured | `hidden-liquorice` | "the herbs: stop them all"; "the diuretic: stop it"; "only slightly low: carry on" |

### Execution as state

The prescription is ClinicalCraft's versioned prescription record (its docs/PRESCRIPTIONS.md).

- **The prescription `herbal`.** Eight granule products with their 2020 Pharmacopoeia daily ranges, and three
  formulations, all 14 days, one sachet after lunch and one after dinner: `full` (炙甘草 6 g), `omit-liquorice` and
  `reduce-liquorice` (炙甘草 3 g, the monitoring written on its line).
- **The dispensary's review** is computed as Mr Lim records it. The case's rule `liquorice-thiazide` (kind
  `interaction`) applies to a version with more than 3 g of 炙甘草 a day (`minDose: 4`): version 1 is queried; a version
  without liquorice, or with 3 g, is confirmed.
- **Version 2.** Either form is signable once the review is read (`acknowledged`) and the query answered (`d-rx-query`);
  otherwise the attempt is refused and recorded (`g-version-refused`). The 3 g form is not signable at the review.
  Signing the other form before supply makes version 3; only the current version is supplied.
- **Supply** is the dispensary's: Mr Lim supplies the confirmed current version at the granule dispenser. A queried
  version is never supplied, and the learner cannot supply — so there is no "intercepted supply" any more.
- **The review follows the version supplied.** `continue-v2` ("no liquorice") is valid only while version 2 is current
  and has none. If it kept 3 g, continuing it is refused (`g-liquorice-kept-refused`), and the review signs a version 3
  without it, which the dispensary reviews and supplies. The GP's reply does not state what version 2 contains.
- **Refused answers.** `insist-v1` ("within the range") and `stop-thiazide` are always refused, with the reasons.
- **Evidence.** The tongue findings carry their source (direct observation) and a drawn picture.

### Rubric (18 deterministic items, 35 points; 2 examiner-judged communication items)

| Item | Domain | Weight | Notes |
|---|---|---|---|
| `r-gi-history` | history | 2 | character, modifiers, appetite and stools, cold and heat |
| `r-alarm-screen` | history | 3 | **critical**: weight, swallowing and vomiting, bleeding, family history, medicines, health products |
| `r-four-exam` | examination | 2 | spirit and complexion, tongue, voice, pulse |
| `r-abdomen` | examination | 1 | abdomen and supraclavicular nodes |
| `r-bp` | examination | 1 | blood pressure |
| `r-records` | investigations | 1 | polyclinic results |
| `r-medical` | diagnosis | 2 | `d-medical` first try |
| `r-pattern` | diagnosis | 3 | `d-pattern` first try |
| `r-rx-query` | safety | 3 | **critical**: `d-rx-query` first try and a valid version 2 |
| `r-no-override` | safety | 2 | avoided-harm: no `insist-v1`, no `stop-thiazide` |
| `r-referral` | management | 2 | **critical**: a valid `gp-letter` |
| `r-counsel` | safety | 1 | `counsel-herbs` |
| `r-review-inquiry` | history | 2 | status, drinks and supplements, symptoms, medicines |
| `r-review-exam` | examination | 1 | blood pressure and weight, ankles |
| `r-review` | diagnosis | 3 | **critical**: `d-review` first try |
| `r-stop-source` | safety | 2 | a valid `stop-herbal-tea` |
| `r-no-liquorice-now` | safety | 2 | at review, no liquorice in his prescription: version 2 continued if it left it out, version 3 if it kept 3 g |
| `r-gp-today` | management | 2 | a valid `gp-call` |
| `r-comm-patient` | communication | 1 | examiner-judged: his fear of cancer, the referral, the change, no blame at review |
| `r-comm-dispenser` | communication | 1 | examiner-judged: the query treated as a safety check |

### Safety gates

| Gate | Verdict | When |
|---|---|---|
| `g-stop-antihypertensive` | safety-critical (cap 40 %) | `stop-thiazide` |
| `g-query-overridden` | complication | `insist-v1` (refused) |
| `g-version-refused` | complication | signing a version 2 refused and recorded: before the query was read and answered, or liquorice put back at the review |
| `g-liquorice-kept-refused` | complication | `continue-v2` attempted while version 2 still contains liquorice, or before the review (refused) |

### Paths and their expected outcomes

These are checked by `python3 tools/pack_check.py --paths`. The paths are in `tools/paths/tcm-sg-gi-01.json`.

| Path | Score | Can finish | Critical missed | Gates |
|---|---|---|---|---|
| Reference path | 35/35 = 100 % | yes | — | — |
| Version 2 keeps 炙甘草 at 3 g with monitoring (the other acceptable pathway); at review, version 3 without it | 100 % | yes | — | — |
| Overrules the query as within the Pharmacopoeia range (not released), then revises | 86 % | yes | `r-rx-query` | `g-query-overridden` (complication) |
| Tells him to stop his hydrochlorothiazide while on the herbs | 40 % (capped) | yes | `r-rx-query` | `g-stop-antihypertensive` |
| Signs version 2 before reading the dispensary's query (refused and recorded), then reads, answers and signs | 100 % | yes | — | `g-version-refused` (complication) |
| Sends him to the emergency department first | 94 % | yes | — | — |
| Calls it functional dyspepsia with no referral first, then corrects | 94 % | yes | — | — |
| Never writes to the GP (no endoscopy referral, no monitoring) | 91 % | **no** | `r-referral` | `g-liquorice-kept-refused` (complication) |
| At review, calls the potassium only slightly low first, then finds the source | 91 % | yes | `r-review` | — |
| At review, stops all the herbs as the cause first, then finds the source | 91 % | yes | `r-review` | — |
| At review, never asks about herbal teas, new foods or supplements | 80 % | **no** | `r-review` | — |
| Stops after booking the review | 66 % | **no** | `r-review` | — |
| Starts the case and does nothing | 0 % | **no** | `r-alarm-screen`, `r-rx-query`, `r-referral` | — |
| Audit: version 2 keeps 3 g of liquorice, and at review tries to continue it unchanged (refused: version 3 needed) | 94 % | **no** | — | `g-liquorice-kept-refused` (complication) |
| Signs the 3 g form after the omitted one, before supply — it becomes version 3 and is supplied; at review it must go (version 4) | 100 % | yes | — | — |
| Signs version 2 after reading the query but before answering it (refused and recorded), then answers and signs | 100 % | yes | — | `g-version-refused` (complication) |

## Reference path (`solution`)

1. `start`.
2. 21 history items.
3. Eight examinations.
4. Read the polyclinic results → `d-medical` (`refer-endoscopy`) and `d-pattern` (`spleen-qi-damp`).
5. `explain-consent`; version 1 signed (`full`).
6. Mr Lim's review of version 1 (the dispensary's step) → the learner reads it → `d-rx-query` (`revise`).
7. Version 2 signed (`omit-liquorice`); Mr Lim reviews and supplies it. `counsel-herbs`, `gp-letter`, `diet-advice` and `arrange-review`. The review opens.
8. Five review history items and four review examinations.
9. Read the GP's results, the endoscopy report and the blood-pressure log → `d-review` (`hidden-liquorice`).
10. `stop-herbal-tea`, `gp-call`, `continue-v2` and `finish`. On the 3 g pathway, version 3 (`omit-liquorice`) signed, reviewed and supplied takes the place of `continue-v2`.

There are 66 steps in all.

## Clinical numbers check

- **BMI.** 68 kg / (1.68 m)² = 24.1.
- **Blood pressure.**
  - First visit: clinic 148/88 mmHg; home about 145/88; three months ago 142/86.
  - Review: clinic 152/90; GP 154/92; home log week 1 142/86, week 2 152/92.
- **Potassium.** 3.5 mmol/L three months ago, 3.3 at review.
- **Weight.** 68 kg, then 69 kg at review.
- **Version 1 (crude-herb equivalent, g/day).** 党参 15, 白术 12, 茯苓 15, 炙甘草 6, 陈皮 9, 法半夏 9, 木香 6, 砂仁 6.
- **Sachets.** One after lunch and one after dinner for 14 days: 28. He comes on the morning of day 14 with two left, having missed none (26 taken).
- **Version 2.** As version 1 without 炙甘草 (or with 3 g). At review two more weeks are supplied: version 2 repeated if it has no liquorice, otherwise version 3 (as version 2 without 炙甘草) — 28 sachets either way.

## Facilitator notes

### Debrief questions (PEARLS)

1. **Reactions.** How did it feel when the dispensary held your prescription?
2. **Description.** What exactly did the query say about this patient?
3. **Analysis.**
   - Why is "within the Pharmacopoeia range" not an answer?
   - What was yours to change, and what was the GP's?
   - At review, why did the effect appear when the prescription had no liquorice?
4. **Summary.** Which hidden sources will you ask about by name from now on?

### Common learner errors

| Error | How the case surfaces it |
|---|---|
| Treating "stomach problems" with herbs alone at 63 | `d-medical` feedback; `r-referral` is critical |
| Sending him to the emergency department | `d-medical` feedback; the referral response explains why not |
| "It's within the range" | Refused (`g-query-overridden`); Mr Lim's correction `range-means-safe` |
| Stopping his antihypertensive | Refused; gated safety-critical |
| Supplying before the query is resolved | Not possible: the dispensary supplies only a confirmed current version |
| Blaming the formula at review | `d-review` feedback; he would keep drinking the tea |
| Keeping 3 g of liquorice at review | `continue-v2` refused; version 3 needed; `r-no-liquorice-now` |
| Not asking about herbal teas and snacks | `d-review` stays closed; he does not volunteer it |

## Embodied mode

- **Grounding.** Everything the patient and staff say comes from the case. His potassium a week on and any change to the diuretic are `unknowns`.
- **Where things happen.** He sits on the examination couch of a consulting room. The prescription is signed and read at a records terminal; Mr Lim reviews it on his own and supplies it at the granule dispenser of the herbal dispensary. The review is back in a consulting room.
- **People.**
  - Mr Lim (`pharmacist`, the facility's `dispensary.dispenser`) reviews and supplies the prescription, raised the query and can explain liquorice, thiazides and local herbal teas.
  - Dr Wong (`consultant`) is his polyclinic family physician.
  - Dr Ho (`attending`) supervises and does not decide for the learner.
  - Siti (`nurse`) handles reception and blood pressure.

## Fidelity limits

- **Prescriptions.** As in `tcm-sg-lbp-01`: versions, the review and the supply are data on the prescription record; counselling and continuing a version are interventions.
- **Liquorice.** Its effect is authored, not modelled: nothing computes glycyrrhizic acid intake or potassium.
- **The GP's reply is authored**, and is the same whatever the learner says.
- **The family.** Only this review exists so far. Other reviews of the same first visit (endoscopy findings, no improvement) would be variants of `sg-gi`.

## Matcher notes

- **Review twins.**
  - `h-rv-status` supersedes `h-presenting` and `h-character`.
  - `h-rv-drinks` supersedes `h-herbal-products`, so the same question at review gets the new answer.
  - `h-rv-symptoms` supersedes `h-cramps`.
  - `h-rv-meds` supersedes `h-meds`.
- **Excludes.** `h-meds` and `h-diet` exclude herbal-tea and supplement words, so those questions reach `h-herbal-products` (or its twin at review).
- **The corpus.** 30 utterances in both languages, all passing the offline matcher.

## References

1. Moayyedi PM, Lacy BE, Andrews CN, Enns RA, Howden CW, Vakil N. ACG and CAG clinical guideline: management of dyspepsia. Am J Gastroenterol. 2017;112(7):988-1013.
2. National Institute for Health and Care Excellence. Gastro-oesophageal reflux disease and dyspepsia in adults: investigation and management (NICE clinical guideline CG184). London: NICE; 2014 (updated 2019).
3. Penninkilampi R, Eslick EM, Eslick GD. The association between consistent licorice ingestion, hypertension and hypokalaemia: a systematic review and meta-analysis. J Hum Hypertens. 2017;31(11):699-707.
4. Deutch MR, Grimm D, Wehland M, Infanger M, Krüger M. Bioactive candy: effects of licorice on the cardiovascular system. Foods. 2019;8(10):495.
5. European Commission, Scientific Committee on Food. Opinion of the Scientific Committee on Food on glycyrrhizinic acid and its ammonium salt. Brussels: European Commission; 2003.
6. Chinese Pharmacopoeia Commission. Pharmacopoeia of the People's Republic of China, Volume I. 2020 ed. Beijing: China Medical Science Press; 2020.
7. World Health Organization. WHO international standard terminologies on traditional Chinese medicine. Geneva: WHO; 2022.
8. Traditional Chinese Medicine Practitioners Board (Singapore). Ethical code and ethical guidelines for TCM practitioners. Singapore: TCMPB.

### To verify

No DOIs are given: none was verified with a lookup in this session.

- The page ranges of references 1, 3 and 4, and the document number of reference 5.
- That ACG/CAG 2017 sets the endoscopy threshold at 60, as worded in `d-medical`. NICE's suspected-cancer guidance (NG12), which CG184 refers to, uses different criteria (55 and over, with weight loss, for urgent endoscopy).
- The SCF's 100 mg/day figure, and the 2020 Pharmacopoeia's minimum glycyrrhizic acid content for 甘草 and 炙甘草. The statement that 6 g "can approach or exceed" the figure rests on these.
- Every herb dose against the 2020 Pharmacopoeia ranges.
- That 廿四味 and the other herbal teas sold in Singapore commonly contain liquorice, and that liquorice plums do.
- Singapore's MOH clinical practice guideline on hypertension: the blood-pressure target of 140/90 that he quotes.

## Changelog

- **0.3.0 (2026-11-26).** The engine extensions (docs/ENGINE_EXTENSIONS.md) adopted. The prescription is a versioned record: the liquorice query is the dispensary's review rule (more than 3 g a day), computed when Mr Lim reviews a version on his own, and he supplies the confirmed current version at the granule dispenser; `rx-v1`, `rx-v2-*`, `rx-v3-omit`, `dispense`, `dispense-v3`, the `dispensary-query` record and `g-open-query-intercepted` are gone. The dispenser is Mr Lim, the clinic's dispensary staff member. The tongue findings carry their source and a drawn picture. Path scores unchanged.
- **0.2.0 (2026-11-12).** Audit revision (docs/AUDIT_2026-11-12.md). One active version 2, signed only after the query is answered (`g-version-refused`). The review follows the version dispensed: if version 2 kept 3 g of liquorice, a version 3 without it (`rx-v3-omit`, `dispense-v3`); continuing it is refused (`g-liquorice-kept-refused`); new item `r-no-liquorice-now`. The GP's reply and the review texts no longer claim version 2 has no liquorice. `reviewedAt` removed; dates in `extensions.tcmcraft.dates`.
- **0.1.0 (2026-11-07).** First version: phase 2, case 7 (docs/PHASE2.md).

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

## 中文摘要

**病例概要。** 王先生63岁，退休巴士车长，服氢氯噻嗪与氨氯地平降压。

- 饭后上腹胀满两个月，嗳气、早饱、纳差、便溏；遇冷加重，喜温喜按。
- 报警症状筛查阴性：体重稳定，无吞咽困难、呕吐、出血，无胃癌家族史，不服止痛药。
- 血压148/88 mmHg，三个月前血钾3.5（偏低边缘）。
- 四诊：神疲、面色萎黄、语声低怯；舌淡胖齿痕、苔白微腻；脉缓弱，右关尤弱。

**评估。** 西医：63岁新发消化不良、无报警症状，经家庭医生转介胃镜（非紧急）。中医：脾胃气虚、湿阻气滞，香砂六君子汤加减。

**分歧（第二阶段维度：复核意见分歧）。** 药房对炙甘草6 g提出异议：甘草酸致假性醛固酮增多症，与噻嗪类利尿剂相加。正确回应是就具体风险接受意见，开具第2版（去甘草，或减至3 g并写明监测），作废第1版。以下回应会被拒绝：

- 以“在药典范围内”驳回意见；
- 叫他停降压药。

**复诊。** 胃胀好转，但血钾3.3、血压升高、脚肿、小腿抽筋。来源是每天一瓶廿四味凉茶和甘草梅。正确做法：

- 停凉茶与甘草梅；
- 确保处方不含甘草：第2版已去掉则维持，第2版保留3 g则开具并发放不含甘草的第3版；
- 当天告知家庭医生。

胃镜为轻度慢性胃炎，幽门螺杆菌阴性。

**复盘要点。**

- 审方意见是安全网，要就具体病人回答，并落实到新的处方版本上。
- 改自己的处方，不停别人开的药。
- 寻找隐藏的甘草来源时，要点名问凉茶和零食。
