"""Reading StatsBomb open data over HTTP, with retries. Nothing is cached on disk."""
import json
import time
import urllib.request

from .config import BASE


def get(path: str):
    """One JSON file from the open-data repository, e.g. 'events/3895302.json'."""
    for i in range(4):
        try:
            with urllib.request.urlopen(f"{BASE}/{path}", timeout=60) as r:
                return json.load(r)
        except Exception:
            if i == 3:
                raise
            time.sleep(3 * (i + 1))
