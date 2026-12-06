# The World in One Day — 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/yawiofjangia/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/yawiofjangia/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

A make.fun entry for the **news-image-20261205** competition: sum up
Saturday 5 December 2026's world news in one image.

`main.py` draws a one-page newspaper front page (1024×1024 PNG) and writes
it to `/output/entry.png`. No network; two runs write byte-identical bytes.
If Pillow or the fonts are missing in the grading sandbox, it falls back to
copying the pre-rendered `entry.png` shipped in this repository.

## The day, in six stories

1. **China** — a truck tyre catches fire in the Jikeng tunnel in Fujian
   late on Friday, trapping a bus in thick smoke; 26 people die, 22 at the
   scene and four more in hospital — the deadliest road tunnel fire in years.
2. **Middle East** — Saudi Arabia steps up its response to Houthi attacks,
   a tanker is hit off Fujairah, and a US F-16 goes down near the Strait of
   Hormuz; its pilot is rescued.
3. **United States** — Nidal Hasan, who killed 13 people at Fort Hood in
   2009, is executed by a 14-soldier firing squad, the US military's first
   firing-squad execution since the Second World War.
4. **Pakistan** — gunmen storm the Reko Diq copper-gold mine in Balochistan
   and seize about 30 hostages; eight people are killed, among them an
   Australian and two South Africans, as troops end the siege.
5. **Space** — China's Tianwen-2 probe touches the asteroid Kamo'oalewa and
   collects China's first asteroid samples; they are due back on Earth in
   2027.
6. **Markets** — stocks slide (S&P 500 −1.5%, Nasdaq −2.4%) as Nvidia misses
   its SEC filing deadline amid the probe into its chief executive; its
   shares fall 7%.
7. **Also** — 23 migrants, four of them children, die as a boat sinks off
   Tunisia; Trump names UN ambassador Mike Waltz as White House press
   secretary; the MI6 chief warns of "potentially catastrophic" risks from AI.

Sources: Reuters, AP, AFP, Xinhua, CNSA, Al Jazeera, CNN.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024×1024, < 1 MiB, deterministic)
```

## License

MIT — see [LICENSE](LICENSE).
