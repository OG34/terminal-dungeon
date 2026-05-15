import os

SCORES_FILE = "scores.txt"


def save_score(name: str, score: int, floor: int, gold: int):
    with open(SCORES_FILE, "a") as f:
        f.write(f"{name}|{score}|{floor}|{gold}\n")


def load_scores():
    if not os.path.exists(SCORES_FILE):
        return []
    entries = []
    with open(SCORES_FILE) as f:
        for line in f:
            parts = line.strip().split("|")
            if len(parts) == 4:
                try:
                    entries.append({
                        "name":  parts[0],
                        "score": int(parts[1]),
                        "floor": int(parts[2]),
                        "gold":  int(parts[3]),
                    })
                except ValueError:
                    pass
    entries.sort(key=lambda e: e["score"], reverse=True)
    return entries


def show_scores():
    entries = load_scores()
    if not entries:
        print("  No scores yet.")
        return
    print(f"  {'RANK':<5} {'NAME':<16} {'SCORE':>7} {'FLOOR':>6} {'GOLD':>6}")
    print("  " + "-" * 45)
    for i, e in enumerate(entries[:10], 1):
        print(f"  {i:<5} {e['name']:<16} {e['score']:>7} {e['floor']:>6} {e['gold']:>6}")
