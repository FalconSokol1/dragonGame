import json
import os
from datetime import datetime

SCORES_FILE = os.path.join("data", "scores.json")


def _load():
    with open(SCORES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(data):
    with open(SCORES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def add_score(username: str, score: int, level: int):
    data = _load()
    data.append({
        "username": username,
        "score": score,
        "level": level,
        "date": datetime.now().strftime("%d.%m.%Y"),
    })
    data.sort(key=lambda x: x["score"], reverse=True)
    data = data[:100]
    _save(data)


def get_top(n: int = 10) -> list:
    data = _load()
    return data[:n]


def get_user_best(username: str) -> dict | None:
    data = _load()
    user_scores = [x for x in data if x["username"] == username]
    if not user_scores:
        return None
    return max(user_scores, key=lambda x: x["score"])
