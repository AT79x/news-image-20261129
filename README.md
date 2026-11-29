# The World in One Day — 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/AT79x/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/AT79x/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A program that draws a newspaper-collage front page summing up
Sunday 29 November 2026 world news in one 1024x1024 image:
cream paper, dark ink, halftone dots, torn paper edges and big
bold display headlines.

Seven stories from the day: Spain votes in a snap election
with the far right in reach of power; Pakistan sends troops
to Saudi Arabia; two tankers hit mines in the Strait of
Hormuz; Russia says 1,246 Ukrainian drones were downed
overnight; Myanmar airstrikes kill more than 60; a magnitude
6.7 earthquake hits Kamchatka; and Macy's 100th Thanksgiving
Day Parade runs after its first-ever delay.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Pure Python 3 standard library, no network, no files read at
runtime. Deterministic: two runs write byte-identical PNGs to
`out/entry.png`.

---

Built with [make.fun](https://make.fun) — referral code `t4a9a15t`.
