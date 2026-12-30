"""Settings: which competition, season and team, and where files go. Change these to build another team's dashboard."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
COMP, SEASON, TEAM = 9, 281, "Bayer Leverkusen"     # 1. Bundesliga 2023/24
DATA = ROOT / "data" / "processed" / "data.json"     # the reduced season
SITE_DATA = ROOT / "docs" / "data.js"                # the same data, loaded by the dashboard
