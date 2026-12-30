.PHONY: data test serve all

data:   ## download the 34 matches and rebuild data/processed/data.json and docs/data.js
	python -m src.leverkusen.build

test:   ## run the 7 data checks
	python -m pytest -q

serve:  ## open the dashboard at http://localhost:8000
	python -m http.server 8000 --directory docs

all: data test
