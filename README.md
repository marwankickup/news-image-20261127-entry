# The World on Friday — 27 November 2026

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/marwankickup/news-image-20261127-entry/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/marwankickup/news-image-20261127-entry/reward.svg)](https://make.fun/bounty/news-image-20261127)

A one-page newspaper front page summing up the world news of Friday 27 November 2026, drawn from reports by Reuters and AP.

Entry for [news-image-20261127](https://make.fun/bounty/news-image-20261127) on make.fun.

## The six stories

1. **Gulf of Oman** — US aircraft shot out the stern of the Palau-flagged M/V Pacific Archer after it left Bandar Abbas and tried to run the US blockade of Iran; propulsion disabled, civilian crew safe.
2. **EU Summit** — EU leaders failed to agree the bloc's budget or a €45bn loan for Ukraine in 2027; talks resume in December.
3. **Gaza** — Izzeldeen al-Hayya, son of Hamas chief Khalil al-Hayya, survived an Israeli dawn airstrike; his sister-in-law was wounded, no one killed.
4. **Nigeria** — Gunmen killed at least 17 villagers in Plateau State, central Nigeria.
5. **US East Coast** — A Thanksgiving storm knocked out power to nearly a million customers at its peak, with 70 mph winds and flight delays.
6. **CPTPP** — The trade bloc agreed in Hanoi to start accession negotiations with the UAE, Indonesia and the Philippines.

## How it is built

`draw_image.py` (Pillow) draws `entry.png` — a 1024×1024 PNG. `main.ts` (Node 22, stdlib only) reads the committed `entry.png`, validates it (magic bytes, per-chunk CRC32, IHDR, IEND trailer, IDAT inflate), and writes it to the output directory. The program runs in the grader with no Python and a read-only repository, so it draws nothing at runtime.
