# Leverkusen 2023/24: the unbeaten season

An interactive dashboard of every Bundesliga match of Bayer Leverkusen's unbeaten title season, built from StatsBomb open data.

**[Open the dashboard](https://amor296.github.io/leverkusen-dashboard/)**

![Dashboard preview](preview.png)

## What it shows

- **The season in one chart:** expected goals (xG) for and against in all 34 matches, with actual goals and draws. Click a match to open it.
- **One match:** shot map (circle size = xG, yellow = goal), the xG race by minute, shots and share of passes.
- **Players:** minutes, goals, xG, non-penalty xG, assists, xA, shots, progressive passes and pressures. Sort any column, switch to per 90, filter by minutes.

## What I found

- **They beat their chances by a lot:** 89 goals from 72.6 xG, and only 24 conceded from 27.8 xG against. They had more xG than the opponent in 29 of 34 matches.
- **Late goals kept the run alive:** Leverkusen scored in the 88th minute or later in 10 of their 34 matches.
- **Grimaldo was a wing-back who played like a forward:** 10 goals from 5.2 xG, plus 13 assists from 9.2 xA.

## How it works

| File | What it does |
|---|---|
| `build.py` | Downloads the 34 matches from StatsBomb open data one at a time and reduces them to `data.json` (122 KB). Raw event files are not kept. |
| `test_data.py` | Checks the data against the real season: 28-6-0, goals 89-24, and goals from shots + own goals equal the score in every match. |
| `index.html` | The dashboard: plain HTML, CSS and JavaScript with hand-drawn SVG, no libraries, no server. |
| `SPEC.md` | The plan: questions, definitions, and a test for every task. |

```bash
python build.py          # about 2 minutes
python -m pytest -q      # 4 checks
# then open index.html
```

## Definitions and limits

- **xG** is StatsBomb's model (`statsbomb_xg`); penalties included, and npxG leaves them out.
- **xA** is the xG of the shot a completed pass set up.
- **Progressive pass:** a completed pass that moves the ball at least 10 yards towards goal and ends in the final 60 yards.
- **Minutes** come from line-ups and substitutions, so red cards are not subtracted, and stoppage time is included.
- **Share of passes** is used as a stand-in for possession.

Data: [StatsBomb open data](https://github.com/statsbomb/open-data), used under its licence. Built by [Amr Alaa](https://amor296.github.io/).
