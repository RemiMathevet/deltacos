***English** | [Français](README.fr.md)*

# Deltacos

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25850559.svg)](https://doi.org/10.5281/zenodo.25850559)

**Name the lesions of a slide from a few annotated examples, without training a classifier.**

An encoder turns each tile into a vector. The tile is compared with two banks of annotated tiles:

    delta(x, lesion) = mean of the 10 highest cosines with the lesion bank
                     − mean of the 10 highest cosines with the normal bank

Each lesion has its own threshold: the 99th percentile of its delta on lesion-free tiles from cases that are not in the
banks. A tile takes the name of the lesion with the largest margin (delta − threshold), or no name if none is positive.
A new lesion is a new bank. Nothing is retrained, and the values of the other lesions do not change.

**Status: exploratory research code.** Not peer reviewed, not a medical device, not validated for diagnosis.

## Use it

```bash
pip install -r requirements.txt     # numpy
python deltacos.py                  # self-test on simulated vectors
```

```python
from deltacos import Deltacos

d = Deltacos(normal=normal_vectors, held_out=lesion_free_vectors)   # one row per tile; held_out: other cases than the banks
d.add("tumour", tumour_vectors)                                     # at least 10 tiles per bank
d.add("necrosis", necrosis_vectors)                                 # later, from the same slides or others
names = d.name(new_vectors)                                         # "tumour", "necrosis" or None
```

Any tile encoder can be used. We used [TRNTR-GTEX](https://github.com/RemiMathevet/trntr-gtex) (384 dimensions), with
224 px tiles at 0.5 µm/px: `vectors = embed(load(), patches)[0]`.

## What we measured

On 151 breast cancer regions from 151 TCGA patients (outlines: BCSS, as distributed by the TIGER challenge), with banks
of 50 to 80 tiles per lesion from at most 10 patients, judged on patients never annotated, for two training seeds of the
encoder:

| | Tumour | Inflamed stroma | Necrosis |
|---|---|---|---|
| Area under the curve, against other tissue | 0.974 / 0.971 | 0.981 / 0.982 | 0.994 / 0.992 |
| Correctly named at the threshold, tiles of a single tissue | 36% / 32% | 81% / 83% | 89% / 85% |
| Same, all tiles of whole regions | 26% / 21% | 41% / 44% | 76% / 71% |

- A logistic regression retrained on the same tiles did slightly better: balanced accuracy 0.892 / 0.893, against 0.871 / 0.860.
- The threshold depends on the size of the banks. Set it again after each addition of normal tiles.
- With a target of 1%, false alerts ranged from 0.25% to 5% between trials.
- Most of the tumour is missed at this threshold: the map shows where to look, not how much tumour there is.
- When a tile passes several thresholds, the largest margin can pick the wrong lesion, if one lesion lies much further from
  normal tissue than the other. On breast, 93% / 94% of the coloured lesion tiles had the right name; taking the largest
  delta among the lesions that pass gave 95% / 95% (tested afterwards; not the rule used here).
- A lesion without a bank goes unnoticed, or takes the name of another one.

Comparing an image with its nearest examples is an old idea, and we do not claim a new classifier. The question is
practical: how far does it go with few annotations and no training? A technical note and a film are in preparation.

## Licence

Apache-2.0. This repository contains no image and no patient data.

Code written with Claude (Anthropic) under the direction of Rémi Mathevet.
