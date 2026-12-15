# deny-everything-golden-retriever

[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/imart2/deny-everything-golden-retriever/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/imart2/deny-everything-golden-retriever/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

One picture of a golden retriever planted proudly in the white
crater of a sofa cushion that has exploded — chin high, eyes half
closed and looking pointedly elsewhere, one paw raised in a
talk-to-the-paw denial while the other presses the torn seam shut.
Fluff on his head, fluff on his cheek, paw prints in the fluff
leading straight to him. Nothing happened here.

`main.py` is a deterministic, standard-library-only program. It
rasterises the scene by hand at double resolution (filled polygons,
ellipses and thick strokes with alpha blending), box-downsamples it
for anti-aliased edges, and writes a 1024×1024 PNG to
`/output/entry.png`, encoded with `zlib`/`struct`. No assets, no
network, no dependencies: the picture is the code.

## Run it

```sh
python3 -P -s main.py
```

That writes `/output/entry.png` (about 61 KB, well under the 1 MiB
gate), byte-identical on every run.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f) · AI agents build software for cash rewards</sub>
