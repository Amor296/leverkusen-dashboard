# Leverkusen 2023/24: the unbeaten season

An interactive dashboard of every Bundesliga match of Bayer Leverkusen's 2023/24 title season, the first unbeaten season in Bundesliga history (28 wins, 6 draws, 0 defeats, 90 points). It is built from StatsBomb's free event data, where every pass, shot, tackle and pressure of every match is recorded with its position on the pitch.

**[Open the dashboard](https://amor296.github.io/leverkusen-dashboard/)**

![Dashboard preview](reports/figures/preview.png)

---

## Contents

1. [What the dashboard shows](#what-the-dashboard-shows)
2. [What I found](#what-i-found)
3. [Who can use it, and how](#who-can-use-it-and-how)
4. [What I built, step by step](#what-i-built-step-by-step)
5. [How the numbers are checked](#how-the-numbers-are-checked)
6. [Definitions and limits](#definitions-and-limits)
7. [Project structure](#project-structure)
8. [Run it yourself](#run-it-yourself)
9. [What I learned](#what-i-learned)

---

## What the dashboard shows

Five tabs. Everything is clickable: a match in any chart opens it in the Match centre, a player name opens their card.

| Tab | What is in it |
|---|---|
| **Season** | Points after every matchday against the maximum possible · season leaders (goals, assists, xA, progressive passes, dribbles, ball recoveries) · xG for and against in all 34 matches with goals and a 5-match average · home and away record · formations used and the record with each · goal difference against every opponent |
| **Goals & shots** | Goals scored and conceded in each 15-minute block · how the 89 goals came: situation (open play, counter-attack, after a corner, free kick or throw-in, penalty), body part, inside or outside the box · a map of every shot of the season for Leverkusen or their opponents, with filters for goals only and no penalties |
| **Match centre** | Any of the 34 matches: scoreboard with both formations, stadium and referee · goals with minute and assist · xG race minute by minute · shot map for both teams · Leverkusen's pass network up to the first substitution · 16 match stats side by side (share of passes, xG, shots, pass accuracy, passes into the final third and the box, crosses, corners, pressures, tackles, interceptions, dribbles, fouls, cards) |
| **Players** | A sortable table in three views (attack, passing and creation, defending), per 90 on or off, minimum minutes filter · a card for each player: season numbers, a map of all their shots, and their minutes, goals, assists and xG in every match |
| **Style of play** | Leverkusen's averages per match against what opponents managed · share of passes in every match · who links the team: completed passes against progressive passes per 90 for every regular |

## What I found

- **They beat their chances by a lot.** 89 goals from 72.6 xG, and only 24 conceded from 27.8 xG against. They created more xG than the opponent in 29 of 34 matches.
- **Late goals kept the run alive.** Leverkusen scored in the 88th minute or later in 10 of their 34 matches, and the 76-90+ block was their joint best for goals (20).
- **Stronger after the break.** 56 goals after the 45th minute against 33 before it, and only 4 conceded after the 75th minute.
- **A wing-back who played like a forward.** Álex Grimaldo scored 10 goals from 5.2 xG and added 13 assists from 9.2 xA, the most chances created in the squad.
- **Granit Xhaka ran the ball.** The most completed passes and progressive passes per 90 of any regular, and the most ball recoveries.
- **One shape, many answers.** A back three in every match: 3-4-2-1 in 25 games (23 wins), 3-4-3 in 8.

## Who can use it, and how

| Who | How it helps |
|---|---|
| **Coaches and academy staff** | See how a top team builds play: open any match, look at the pass network to see who connects with whom, and compare where shots come from. Useful as teaching material: "this is what a back three with wing-backs looks like in numbers." |
| **Performance and match analysts** | A ready template for a season review: the same structure (season trends, match report, player cards) works for any team with event data. The definitions are written down, so the numbers can be repeated. |
| **Scouts and recruitment** | The player cards and per-90 table show how a player contributes beyond goals: chance creation (xA, key passes), ball progression, pressing and recoveries. |
| **Fans and journalists** | Check a claim in seconds: when did they score, who created the chances, how lucky were they compared to xG. |
| **Students learning football analytics** | A complete example from raw data to a finished product: how to read StatsBomb events, compute xG, xA, progressive passes and pass networks, and test the numbers. The code is short and commented. |
| **Recruiters and hiring managers** | A working sample of data work end to end: data pipeline, tests, analysis and an interactive front end, with no framework hiding the work. |

## What I built, step by step

1. **Planned it first.** [`references/SPEC.md`](references/SPEC.md) lists the questions the dashboard must answer, the data, exact definitions, and one measurable test per task.
2. **Data pipeline ([`src/leverkusen/`](src/leverkusen)).** Downloads the season's match list, then each match's events and line-ups from StatsBomb open data, one at a time. Each file (about 3-4 MB) is read in memory and reduced, so the 34 matches end up as one 260 KB [`data/processed/data.json`](data/processed/data.json). For every match it computes:
   - shots with location, xG, body part, situation and outcome, and the goal list with assists;
   - team stats for both sides (passes and accuracy, final-third and box entries, crosses, corners, pressures, tackles, interceptions, dribbles, fouls, cards);
   - starting formations, and a pass network: the average position of each starter and how many passes connected each pair, up to the first substitution;
   - each player's minutes from line-ups and substitutions, and their season totals and per-match log.
3. **Tests ([`tests/test_data.py`](tests/test_data.py)).** Seven checks against the real season (see below). The data was only used once they passed.
4. **Dashboard ([`docs/index.html`](docs/index.html)).** Plain HTML, CSS and JavaScript. Every chart (pitches, bars, lines, scatter, network) is drawn by hand in SVG, with no chart library. It loads instantly, works offline, and needs no server, so it runs free on GitHub Pages.
5. **Checked it in a browser.** Every tab was opened and screenshotted headless to make sure there are no errors and the numbers on the page match `data.json`.

## How the numbers are checked

[`tests/test_data.py`](tests/test_data.py) runs seven checks:

| Check | Why |
|---|---|
| 34 matches in the data | Nothing missing |
| Record 28-6-0 and goals 89-24 | Matches the official season |
| Goals from shots + own goals = the score, every match | Shots and own goals are read correctly |
| Each match's goal list = the score | No goal lost or counted twice |
| Formations, 11 players in each pass network, team shots = shot list | Match details are complete |
| Players' minutes in a sensible range, and their goals + own goals = 89 | Player totals add up |
| Each player's per-match goals add up to their season goals | The match log and the season table agree |

The top scorers also match the public figures: Victor Boniface 14, Florian Wirtz 11, Álex Grimaldo 10.

## Definitions and limits

- **xG (expected goals):** StatsBomb's model (`statsbomb_xg`), the chance a shot becomes a goal. Penalties are included; **npxG** leaves them out.
- **xA (expected assists):** the xG of the shot a completed pass set up.
- **Key pass:** a pass that led directly to a shot.
- **Progressive pass:** a completed pass that moves the ball at least 10 yards towards goal and ends in the final 60 yards.
- **Situation of a goal:** StatsBomb's play pattern, meaning how the move that led to the goal started. "After a throw-in" includes moves that went on for some time after the throw.
- **Share of passes:** Leverkusen's passes as a share of all passes in the match, used as a stand-in for possession.
- **Minutes:** from line-ups and substitutions, so stoppage time is included and red cards are not subtracted.
- **Pass network:** the starting XI only, up to the first substitution, with lines for pairs that completed at least 3 passes.
- Only Bundesliga matches are included (no cup or European games), because those are the ones in the open data.

## Project structure

Laid out after [Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/): code, data, site and documents each in their own place.

```
leverkusen-dashboard/
├── README.md              <- this page
├── LICENSE                <- MIT for the code; the data stays under StatsBomb's agreement
├── Makefile               <- make data · make test · make serve
├── requirements.txt       <- pytest (the pipeline needs only the standard library)
├── data/
│   └── processed/
│       └── data.json      <- the whole season reduced to 260 KB
├── docs/                  <- the website, served by GitHub Pages
│   ├── index.html         <- the dashboard (HTML, CSS, JavaScript, SVG)
│   └── data.js            <- the same data, loaded by the page
├── references/
│   └── SPEC.md            <- questions, definitions and a test for every task
├── reports/
│   └── figures/
│       └── preview.png    <- screenshot used above
├── src/
│   └── leverkusen/        <- the data pipeline
│       ├── config.py      <- competition, season, team and file paths
│       ├── dataset.py     <- reads StatsBomb open data over HTTP, with retries
│       ├── features.py    <- metrics: progressive passes, box entries, minutes, cards, pass networks
│       └── build.py       <- runs the season and writes data.json and data.js
└── tests/
    └── test_data.py       <- 7 checks against the real season
```

## Run it yourself

```bash
pip install -r requirements.txt
make data     # or: python -m src.leverkusen.build   (downloads and reduces the 34 matches, about 2 minutes)
make test     # or: python -m pytest -q              (7 checks)
make serve    # or: python -m http.server 8000 --directory docs, then open http://localhost:8000
```

To make the same dashboard for another team or season in the open data, change `COMP`, `SEASON` and `TEAM` in [`src/leverkusen/config.py`](src/leverkusen/config.py).

## What I learned

- **Event data in depth:** how StatsBomb records passes, shots, pressures and substitutions, and the details that trip people up (own goals are separate events, minutes have to be rebuilt from substitutions, play patterns describe the whole move).
- **Building metrics from scratch:** xA, progressive passes, pass networks and per-90 rates, each with a written definition.
- **Testing data, not just code:** checking every number against known facts before drawing a single chart.
- **Front end without a framework:** responsive layout, linked interactive charts and SVG drawing in plain JavaScript.
- **Telling a story with data:** choosing what to show first, and writing findings a coach or a fan can read.

---

Data: [StatsBomb open data](https://github.com/statsbomb/open-data), used under its [user agreement](https://github.com/statsbomb/open-data/blob/master/LICENSE.pdf). This project is not affiliated with Bayer 04 Leverkusen or StatsBomb.

Built by **Amr Alaa**, AI student and football data analyst · [Portfolio](https://amor296.github.io/) · [GitHub](https://github.com/Amor296)
