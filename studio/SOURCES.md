# Other people's work in TCMCraft Studio

Everything listed here may be used in a public repository and on a public page. Nothing else was taken from outside.
None of these files is committed here; the build reads them from copies you fetch yourself, and the built scenes hold
only what was made from them.

| What is used | Licence | Where from | How it is used |
|---|---|---|---|
| Body mesh, its shape targets and rig weights | CC0 | MakeHuman, `makehuman/data` (makehumancommunity.org) | The patients' bodies and hands |
| Lumbar spine, pelvis, sacrum, ribs, kidneys | CC BY 4.0 | HuBMAP Human Reference Atlas, 3D Reference Object Library, male | Fitted to Mr Tan, simplified |
| ICT-FaceKit light face model: mean head, 100 identity shapes, expression shapes, teeth, gums, lashes | MIT, (c) 2020 USC Institute for Creative Technologies | GitHub `USC-ICT/ICT-FaceKit`, commit `da5f95a` | The shape of the heads, mouths and lids |
| Rocketbox avatar library: head colour, relief and gloss maps and head meshes of `Business_Male_02`, `Business_Male_07`, `Female_Adult_11`, `Male_Adult_09` (map names `m008`, `m017`, `m018`, `f011`) | MIT, (c) 2020 Microsoft | GitHub `microsoft/Microsoft-Rocketbox`, commit `0943055` | The skin of the heads |

## The patients are nobody

The scan model is an average of light-stage scans with directions in which people differ. The photographic maps come from
library characters. Each patient is put together from parts:

- **Shape:** a part of one or more fits to the library heads, plus random amounts of the scan model's own directions.
- **Skin:** tone from one map, fine grain from another, lines and brows from others; the light in the photographs is taken
  out, the colour is set to the published measurements in `README.md`, and lips, hair, moles and the neck are made here.

The mix is written down in `build/scan.py` (`WHO`). Do not give a patient one source's shape and the same source's whole
skin: the result would be that library character.

## MIT licence, for ICT-FaceKit and Rocketbox

Copyright (c) 2020 USC Institute for Creative Technologies
Copyright (c) 2020 Microsoft

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
