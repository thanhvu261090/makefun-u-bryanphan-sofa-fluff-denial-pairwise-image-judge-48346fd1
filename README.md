[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/thanhvu261090/makefun-u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/thanhvu261090/makefun-u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# Sofa Fluff Denial

A golden retriever sits proudly in front of a teal sofa whose cushions
have clearly just exploded. Fluff is everywhere — on the floor, in the
air, on the dog's head, ear, nose and paw. The dog, halo slightly
tilted, eyes sliding sideways, maintains one position: "Wasn't me."

## How it works

`main.py` is a stdlib-only Python program (no Pillow, no installs). It
draws the whole editorial-cartoon scene from primitives — ellipses,
rounded rectangles, polygons, arcs and a tiny bitmap font for the
speech bubble — onto a 2048x2048 buffer, box-downsamples it to
1024x1024 for smooth edges, and encodes the PNG by hand with
`zlib`/`struct`.

The output is written to `entry.png` inside
`os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")`.

## Run

```sh
python3 -P -s main.py
```

That produces a 1024x1024 PNG, well under 1 MiB, every run identical.

The joke is in the details: the raised eyebrow, the sideways glance
away from the ripped cushions, the crooked picture frame, and the
single puff of fluff still stuck to the innocent paw.
