# news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/MARUGAMIII/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/MARUGAMIII/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A one-page newspaper front page summing up the world's news of **Friday 27 November 2026**, drawn entirely in code.

`main.py` (Python 3.13, standard library only, no network) draws the page with an embedded 5x7 bitmap font and writes a 1024x1024 PNG to `/output/entry.png`. The run is deterministic: two runs write the same bytes.

## The day's stories

- **Kuwait** — two Italian Rheinmetall technicians killed in a drone attack on an air-defence site; Italy and Kuwait blame Iran, Iran denies it.
- **Gulf of Oman** — the US military says it disabled the Palau-flagged Pacific Archer, which tried to run its blockade of Iranian ports; crew unharmed.
- **Europe** — the EU summit ends with no deal on the 2028-2034 budget or the 45bn euro loan for Ukraine.
- **Ukraine** — President Zelensky tells the BBC that Putin "can't be a friend" and warns US Patriot delays cost lives.
- **United States** — the Thanksgiving nor'easter leaves nearly a million customers without power at its peak; the 100th Macy's parade moves to Saturday, a first.
- **Markets** — Chinese stocks surge the most in two years (Shanghai +3.7%, CSI 300 +4.2%) on promised state-backed support.
- **Kenya** — doomsday cult leader Paul Mackenzie is found guilty of the manslaughter of 123 followers.
- **United Nations** — the FAO and WFP warn hunger will worsen in 16 hotspots, with famine risk in Sudan and South Sudan.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
