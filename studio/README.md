# TCMCraft Studio · 临床工作室

The clinic of this pack as a place to work in with your hands: look at the patient, read the tongue under
three lamps, feel the pulse at cun, guan and chi, needle a back by its bony landmarks, do tuina, and find,
weigh and release the herbs. It runs on its own page, and as ClinicalCraft's hands-on window.

**Everything here is synthetic and has not been reviewed by a clinician.** The people are invented: their heads are mixed from a
scan-based face model and several photographed library characters, so that none is a likeness of a real person
([SOURCES.md](SOURCES.md)). Findings, prescriptions, scoring and safety gates come from the pack's cases and
are read from them, never restated: `node tools/facts.mjs --check` fails when they drift apart.

## What it adds to the cases, and what it does not

- It fires the cases' own interventions (`acu-prep`, `acu-insert`, `acu-remove`, `acu-document`, `tuina`,
  `dispense`) and, in an engine that listens, their own findings. It adds no clinical fact to a case.
- Needle depths other than BL23's, the pressures of tuina, and how firmly each pulse is felt are **authored
  for the simulation**. Treat them as teaching values, not as guidance.
- The insomnia case's supine needling has no station yet. It is still done from the Treat tab.

## On foot

One walks the clinic with ClinicalCraft's own keys, and works from where one stands. The close-up view is one press away.

| | |
|---|---|
| W A S D, arrows | walk, turn; Shift hurries, C crouches, or sits down at the desk |
| Drag, or hold the mouse with "Look with the mouse" | look; the wheel narrows the gaze |
| E, or a short press on it | use what is in reach: doors, the patient's wrist, the ring light, the trolley's gel, needles, swabs and sharps bin, a herb drawer |
| F R, Z X, [ ] | the fine controls of the act in hand: pressure, place, depth, lean and direction |
| Space | hold: turn the needle, press on a bleeding point, work with the hands |
| T | talk: ask in your own words, or ask the patient to look at you, turn the head, put out the tongue, breathe deeply, lie down |

On a touch screen there is a pad for walking, and every control has a button. Answers are the case's own: a question it
cannot match is not answered, and nothing is made up. Of the cases' 299 sample questions, 290 are answered rightly, 9 are
not understood and none is answered wrongly (`tools/test.ts`).

## Measured against published references

Run `python build/measure_skin.py <tan|lim|ong>` and `node tools/test.ts` to repeat these.

| What | Here | Published | Source |
|---|---|---|---|
| Height and weight | 170.0 cm 78.0 kg; 158.0 cm 52.0 kg; 168.0 cm 68.0 kg | the cases' own records | `content/cases` |
| Cheek colour, L\*a\*b\* | 58.8 11.5 14.3; 59.2 11.4 14.3; 58.8 11.5 14.4 (Mr Tan, Ms Lim, Mr Ong; set) | 58.9 11.4 14.2 | [1] |
| Forehead | 59.9 11.7 14.8; 59.0 11.6 14.7; 58.7 11.7 14.2 (from the photographs, 2 to 4 lighter than published) | 56.4 11.7 16.3 | [1] |
| Back of the hand | 55.5 9.9 17.1 (sun-browned) | 57.9 9.3 16.1 | [1] |
| Healthy tongue, bare edge | 65.5 22.5 6.1 | 68.0 24.8 5.2 | [2] |
| Radial artery depth at cun, guan, chi | 3.60, 2.74, 3.36 mm (set) | 3.60, 2.74, 3.36 mm | [3] |
| Cun and chi from guan | 11.4 mm distal, 14.9 mm proximal (set) | the same | [3] |
| Radial artery, in from the wrist's thumb side at guan | 11.5, 9.2, 10.5 mm (Mr Tan, Ms Lim, Mr Ong; set at a fifth of the wrist's width) | 9.4 mm (SD 1.1) from the radial styloid to where its palmar branch leaves | [6] |
| Each fingertip from its place on the artery | 2.3 to 3.8 mm; index 14.9 mm from guan, ring 17.6 mm, as fingertips are too wide to stand closer | cun 11.4 mm, chi 14.9 mm | [3], `tools/wrist.ts` |
| Line between the iliac crests | 5 mm from the lower edge of L4 | L4 body or its lower edge in most men | [4] |
| BL23 depth taught | 20 to 31 mm | 0.8 to 1.2 cun (20 to 31 mm) | [5] |
| Lamps | 6501 K, 4773 K, 2560 K (computed) | daylight D65, ring light, warm lamp | `src/tongue/spectra.ts` |

"Set" means the value was put in from the paper, not measured from something independent.

1. Xiao K et al. 2017, *Skin Res Technol* 23:21-29, [doi 10.1111/srt.12295](https://doi.org/10.1111/srt.12295) (Chinese group). Found through PubMed; the means were read from a page reproducing the paper's Table 2.
2. Kainuma M et al. 2015, [doi 10.1186/s12906-015-0904-0](https://doi.org/10.1186/s12906-015-0904-0). PubMed.
3. Kim J et al. 2015, [doi 10.1155/2015/381634](https://doi.org/10.1155/2015/381634). PubMed.
4. Snider KT et al. 2008, [doi 10.1097/BRS.0b013e318166f58c](https://doi.org/10.1097/BRS.0b013e318166f58c). PubMed.
5. Gao et al. 2017, [doi 10.13703/j.0255-2930.2017.08.012](https://doi.org/10.13703/j.0255-2930.2017.08.012). PubMed. A safe depth depends on the patient's build: Chen et al. 2022, [doi 10.13703/j.0255-2930.20210820-k0007](https://doi.org/10.13703/j.0255-2930.20210820-k0007). PubMed.

6. Kasikcioglu N et al. 2024, [doi 10.1007/s00276-024-03554-z](https://doi.org/10.1007/s00276-024-03554-z). PubMed. Measured from bone in 19 dissected hands, so it is a check of the right neighbourhood, not of the same distance.

Point locations follow the WHO Standard Acupuncture Point Locations in the Western Pacific Region (2008).
Blood's absorption is from S. Prahl's tables (omlc.org).

## Other people's work in it

[SOURCES.md](SOURCES.md) lists every outside source with its licence and notice: MakeHuman (CC0), the HuBMAP Human
Reference Atlas (CC BY 4.0), USC's ICT-FaceKit (MIT) and Microsoft's Rocketbox (MIT). Everything else (rooms, furniture,
clothes, hair, body skin, tongue, herbs, hands' poses, prints, code) was made for this pack.

## Build

The pictures and models are built, not committed. In Blender's Python (`pip install bpy`, 5.x) with numpy, scipy
and Pillow, a MakeHuman checkout (`MAKEHUMAN`), the atlas model (see `build/back.py`), ICT-FaceKit's light model
(`FACE_SCAN`) and the Rocketbox heads named in SOURCES.md (`FACE_PHOTO`, see `build/scan.py`):

```bash
cd studio/build
python tiles.py /tmp/tiles && python prints.py /tmp/prints
python build_consult.py tan <assets>/consult-tan .8 room     # then lim, ong without `room`; and once more tan without it
python build_treat.py <assets>/treat-tan .8 room && python build_treat.py <assets>/treat-tan .8
for w in tan lim ong; do python build_face.py $w <assets>/face-$w .8; done
python build_hands.py <assets>/hands .8 && python build_disp.py <assets>/dispensary .8
python lobby.py <assets>/lobby .8
for r in consult dispensary; do python build_back.py $r <assets>/$r-back .8; done        # the wall behind the visitor
python chart.py <assets>/treat-tan /tmp/prints/points.png
python publish.py <assets> tiles prints consult-tan:tan_head1600 consult-tan:tan_body1600 ...   # names: each scene.json's `skin`
```

The page, as one folder to host anywhere:

```bash
node tools/pack.mjs <assets> dist
```

In ClinicalCraft (docs/HANDS_ON.md there): copy `<assets>` to its `assets/local/tcm-studio`, then

```bash
CLINICALCRAFT_HANDS_ON=../TCMCraft/studio npm run build
```

## Check

```bash
node tools/facts.mjs --check                                   # the studio's facts are the cases'
node --experimental-transform-types tools/test.ts              # every procedure's rules, for all seven cases
xvfb-run -a node --experimental-transform-types tools/walk.ts <assets>   # works every procedure to its end, all seven cases
sh offscreen/build.sh && xvfb-run -a node --experimental-transform-types tools/page.test.ts dist   # a simulated visitor presses everything
xvfb-run -a node --experimental-transform-types tools/foot.ts <assets>   # whatever can be used is in reach on foot, and nobody walks through furniture
xvfb-run -a node --experimental-transform-types tools/wrist.ts <assets>  # where the three fingertips rest on each wrist
tools/shot.sh <assets> out.png needle do=needles               # a picture of any station, worked by a script
```

## Layout

`src/core` the renderer (WebGL 2, no dependencies) · `src/tongue` optics and surface · `src/hands` the
procedures' rules, with no drawing in them · `src/app` the stations and their controls · `src/data` facts
generated from the cases · `page` the standalone page · `host` ClinicalCraft's way in · `build` the Blender side ·
`offscreen` drawing without a browser, for tests and pictures.

## Known gaps

- Speed is unmeasured on a real graphics card: checks draw on a software renderer (about 60 to 70 draws and 200,000 to 950,000 triangles a frame). The picture lowers its own resolution when frames run late.
- Not yet opened in a real browser or on a phone; `page.test.ts` simulates the page (jsdom, found through `DOM_FROM`) and draws offscreen.
- On foot the doctor has arms but no body, and only Mr Tan's room has a couch. The on-screen controls have been checked by the simulated visitor, not seen in a browser.
- The needling of the two insomnia cases (face up) has no station.
- Needle depths other than BL23, needle feel and tuina pressure are authored for teaching and unreviewed by a clinician.
- Shoulder width, seated, is 45.8, 39.4 and 44.8 cm; no published table was checked against it.
- Cloth does not move with the breath, and hair is still as it was combed.
- The packed page is 75 MB in all: about 4 MB before the first view, and 7 to 11 MB more for each patient in each room. The built scenes are not in the repository; build them as above.
