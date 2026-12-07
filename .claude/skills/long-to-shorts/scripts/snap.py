#!/usr/bin/env python3
"""Подгоняет границы шортсов под начало/конец фраз (идея из claude-shorts, MIT).

python3 snap.py <words.json> <candidates.json> [--out shorts.json] [--min 15] [--max 59]

candidates.json — то, что выбрал Claude:
  [{"id": 1, "from": 1520, "to": 1610, "hook": "…", "title": "…", "score": 87}, …]
  from/to — номера слов (из transcript.txt).

Правила: начало сдвигается на начало фразы (не дальше 2 фраз назад, не больше 6 с),
конец — до конца фразы (вперёд до 4 с). Длина зажимается в [min, max].
Печатает таблицу и пишет shorts.json с полями keep ("от-до" для clean-cut), start, end, dur, text.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

END = (".", "?", "!", "…")


def ts(t: float) -> str:
    m, s = divmod(t, 60)
    return f"{int(m):02d}:{s:04.1f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("words")
    ap.add_argument("cands")
    ap.add_argument("--out", default=None)
    ap.add_argument("--min", type=float, default=15)
    ap.add_argument("--max", type=float, default=59)
    a = ap.parse_args()
    W = json.loads(Path(a.words).read_text(encoding="utf-8"))["words"]
    C = json.loads(Path(a.cands).read_text(encoding="utf-8"))
    n = len(W)

    def is_start(i: int) -> bool:
        return i == 0 or W[i - 1]["p"].endswith(END) or W[i]["s"] - W[i - 1]["e"] > 0.7

    def is_end(i: int) -> bool:
        return i == n - 1 or W[i]["p"].endswith(END) or W[i + 1]["s"] - W[i]["e"] > 0.7

    res = []
    for c in C:
        lo, hi = max(0, int(c["from"])), min(n - 1, int(c["to"]))
        # начало: назад к началу фразы (≤ 6 с)
        i = lo
        while not is_start(i) and i > 0 and W[lo]["s"] - W[i - 1]["s"] <= 6:
            i -= 1
        lo = i if is_start(i) else lo
        # конец: вперёд до конца фразы (≤ 4 с)
        j = hi
        while not is_end(j) and j < n - 1 and W[j + 1]["e"] - W[hi]["e"] <= 4:
            j += 1
        hi = j if is_end(j) else hi
        # длина: слишком длинный — обрезаем по последнему концу фразы до max
        if W[hi]["e"] - W[lo]["s"] > a.max:
            k = hi
            while k > lo and (W[k]["e"] - W[lo]["s"] > a.max or not is_end(k)):
                k -= 1
            hi = k if k > lo else hi
        dur = W[hi]["e"] - W[lo]["s"]
        warn = "короткий" if dur < a.min else ("длинный" if dur > a.max else "")
        res.append({**c, "from": lo, "to": hi, "keep": f"{lo}-{hi}",
                    "start": W[lo]["s"], "end": W[hi]["e"], "dur": round(dur, 1),
                    "text": " ".join(w["p"] for w in W[lo:hi + 1]), "warn": warn})

    for r in res:
        first = " ".join(w["p"] for w in W[r["from"]:r["from"] + 8])
        last = " ".join(w["p"] for w in W[max(r["from"], r["to"] - 6):r["to"] + 1])
        print(f"#{r.get('id')} {ts(r['start'])}–{ts(r['end'])} ({r['dur']} с) слова {r['keep']}"
              f"{' ⚠ ' + r['warn'] if r['warn'] else ''}\n   начало: {first} …\n   конец:  … {last}")
    if a.out:
        Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
