# SPEC: Leverkusen 2023/24 season dashboard

## Goal
An interactive web dashboard of Bayer Leverkusen's unbeaten 2023/24 Bundesliga season, built from StatsBomb open data.
One static page (no server, opens instantly on GitHub Pages), so a recruiter or coach can explore it in a minute.

## Questions it answers
1. How dominant were they over the season? (results, goals, xG for and against, match by match)
2. What happened in any one match? (shot map, xG race by minute, key numbers)
3. Who drove it? (player table: minutes, goals, xG, assists, xA, progressive passes, all per 90 as well)

## Data
- StatsBomb open data, competition 9 (1. Bundesliga), season 281 (2023/24): 34 matches, all Leverkusen.
- Files are downloaded one at a time and reduced to a small `data.json`; the raw event files are not kept (disk space).
- Definitions:
  - xG: StatsBomb's `statsbomb_xg`. Penalties included and flagged.
  - xA: the xG of the shot a pass set up (`assisted_shot_id`).
  - Progressive pass: a completed pass that moves the ball at least 10 yards towards goal and ends in the final 60 yards.
  - Minutes: from the starting XI and substitution events. Red cards are not subtracted (small error, stated in the README).

## Tasks and tests
| # | Task | Test |
|---|---|---|
| D1 | `build.py` downloads the 34 matches and writes `data.json` | 34 matches in the file |
| D2 | Match results from the events | Season record matches the real one: 28 W, 6 D, 0 L, goals 89-24 |
| D3 | Shots and xG per match | Goals from shots + own goals = the score in `matches.json` for every match |
| D4 | Player table | Every player's minutes are between 1 and 34 x 130; players' goals + own goals for = 89 |
| D5 | `index.html`: season view, match view, player table, from `data.json` | Opens with no console errors; every match can be selected; numbers on the page equal `data.json` |
| D6 | README with a screenshot and the main finding in one sentence | Link works on GitHub Pages |

## Out of scope
Other teams' seasons, video, any data that is not open.
