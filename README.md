# Leverkusen 2023/24: the unbeaten season

An interactive dashboard of every Bundesliga match of Bayer Leverkusen's unbeaten title season, built from StatsBomb open data.

**[Open the dashboard](https://amor296.github.io/leverkusen-dashboard/)**

![Dashboard preview](preview.png)

## What it shows

Five tabs, all from the 34 matches' event data:

- **Season:** the points race against the maximum, season leaders, xG for and against in every match with a 5-match average, home and away, formations used and the record with each, and goal difference against every opponent.
- **Goals & shots:** when the goals came (15-minute blocks), how they came (situation, body part, inside or outside the box), and every shot of the season for either side, with filters for goals only and no penalties.
- **Match centre:** any of the 34 matches: scoreboard with formations, stadium and referee, goals with assists, xG race, shot map, Leverkusen's pass network up to the first substitution, and 16 match stats side by side.
- **Players:** a sortable table in three sets (attack, passing and creation, defending), per 90 on or off, and a card for each player with a season shot map and minutes, goals, assists and xG in every match.
- **Style of play:** passes, pressures and box entries per match against opponents, share of passes over the season, and who links the team (completed against progressive passes per 90).

## What I found

- **They beat their chances by a lot:** 89 goals from 72.6 xG, and only 24 conceded from 27.8 xG against. They had more xG than the opponent in 29 of 34 matches.
- **Late goals kept the run alive:** Leverkusen scored in the 88th minute or later in 10 of their 34 matches.
- **Grimaldo was a wing-back who played like a forward:** 10 goals from 5.2 xG, plus 13 assists from 9.2 xA.

## How it works

| File | What it does |
|---|---|
| `build.py` | Downloads the 34 matches (events and line-ups) from StatsBomb open data one at a time and reduces them to `data.json` (260 KB). Raw event files are not kept. |
| `test_data.py` | 7 checks against the real season: 28-6-0, goals 89-24, goals equal the score in every match, every goal list and line-up complete, player match logs add up. |
| `index.html` | The dashboard: plain HTML, CSS and JavaScript with hand-drawn SVG charts, no chart library, no server. |
| `SPEC.md` | The plan: questions, definitions, and a test for every task. |

```bash
python build.py          # about 2 minutes
python -m pytest -q      # 7 checks
# then open index.html
```

## Definitions and limits

- **xG** is StatsBomb's model (`statsbomb_xg`); penalties included, and npxG leaves them out.
- **xA** is the xG of the shot a completed pass set up.
- **Progressive pass:** a completed pass that moves the ball at least 10 yards towards goal and ends in the final 60 yards.
- **Minutes** come from line-ups and substitutions, so red cards are not subtracted, and stoppage time is included.
- **Share of passes** is used as a stand-in for possession.

Data: [StatsBomb open data](https://github.com/statsbomb/open-data), used under its licence. Built by [Amr Alaa](https://amor296.github.io/).
