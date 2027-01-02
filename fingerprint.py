#!/usr/bin/env python3
"""Recalculate the anime fingerprint reviews, with Python 3.10+ and no dependencies.

    python fingerprint.py
    python fingerprint.py --anime Anime.txt --verify Fingerprint-Review-3.html
    python fingerprint.py --out new_results --sensitivity

The default input is the parsed snapshot at the end of this file. It contains scores,
arc boundaries, scene grades and other source fields, never predicted matches.
--anime re-parses the original ASCII database instead. Output includes CSV, JSON and a Markdown peak comparison.
--verify reads saved HTML only after computing the results. Use the historical
input for verification. A changed database can produce different matches.

Source: gitgudoizys/anime-review-claude22 at ef13484441c71456d2da1088b83249da187f99a3.
This file consolidates the original Python experiments and replaces runtime
source rewriting with explicit options. Review 2 and 3 remain frozen for comparison.
The original modular code and narrative renderer are separate in the archive.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from html.parser import HTMLParser
from pathlib import Path
from statistics import median, pstdev as sd, pvariance

SOURCE_BLOB = "1b99afca7116789ab159858988f32a6c370d69fd"
LENGTHS = {"12%": (0.12, 2), "8% / 2": (0.08, 2), "8%": (0.08, 1),
           "2 eps": (0.0, 2), "1 ep": (0.0, 1)}


def peak_minimum(n, length):
    """Keep historical settings rounded up. Round the new 9% rule half up."""
    if length == "9%":
        return max(1, (9 * n + 50) // 100)
    if length == "9% ceil":
        return (9 * n + 99) // 100
    rate, minimum = LENGTHS[length]
    return max(minimum, math.ceil(rate * n))

# 1. Read the ASCII grid. Read-only parts of review_helper/database.py and
# review_helper/analysis.py, plus Python equivalents of the scene and arc mapping.


HEADERS = ["Installment", "Score", "Episodes", "Ratings", "Arcs", "9+ Episodes", "10/10 Episodes",
           "Music", "Favourite Scenes", "Review", "History"]
# Columns whose lines were only wrapped by the table writer -> glue back together with a space.
SPACE_JOINED = {"Installment", "Score", "Episodes", "Ratings", "9+ Episodes", "10/10 Episodes", "Favourite Scenes"}
EPISODE_MARK = re.compile(r"^\{\d+\}")
CATEGORY_LINE = re.compile(
    r"^(===|(?:Main|Story / Plot|Non-[Pp]lot|Humou?r|Fan-service Toleration|Dialogue|World-building|"
    r"Characters|Visuals|Sound|Enjoyment):\s*[\d.]+\s*/\s*10)")


def split_row(line: str, headers: list[str]) -> list[str]:
    cells = [c.strip() for c in line.strip()[1:-1].split("|")]
    extra = len(cells) - len(headers)
    if extra > 0:  # a stray '|' inside free text: fold it back into the Review column
        r = headers.index("Review") if "Review" in headers else len(headers) - 1
        cells[r:r + extra + 1] = [" | ".join(c for c in cells[r:r + extra + 1] if c)]
    while len(cells) < len(headers):
        cells.append("")
    return cells


@dataclass
class Row:
    cells: dict[str, str]                 # column -> text, ready to display
    lines: dict[str, list[str]] = field(default_factory=dict)   # column -> original non-empty lines

    @property
    def installment(self) -> str:
        return self.cells.get("Installment", "")

    @property
    def is_average(self) -> bool:
        return self.installment == "Average"

    @property
    def score(self) -> float | None:
        m = re.match(r"\s*([\d.]+)", self.cells.get("Score", ""))
        try:
            return float(m.group(1)) if m else None
        except ValueError:
            return None


@dataclass
class Show:
    name: str
    rating: float | None
    rows: list[Row]

    @property
    def dropped(self) -> bool:
        return "[DROPPED]" in self.name

    @property
    def title(self) -> str:
        return self.name.replace("[DROPPED]", "").strip()

    @property
    def installments(self) -> list[Row]:
        return [r for r in self.rows if not r.is_average]

    @property
    def average(self) -> Row | None:
        return next((r for r in self.rows if r.is_average), None)


def _finish_cell(col: str, lines: list[str]) -> str:
    if col in SPACE_JOINED:
        return " ".join(lines)
    if col == "Review":
        paras: list[str] = []
        for ln in lines:
            if not paras or EPISODE_MARK.match(ln) or CATEGORY_LINE.match(ln):
                paras.append(ln)
            else:
                paras[-1] += " " + ln
        return "\n".join(paras)
    return "\n".join(lines)


def parse_text(text: str) -> list[Show]:
    shows: list[Show] = []
    name = None
    rating = None
    headers: list[str] = list(HEADERS)
    cur: dict[str, list[str]] | None = None
    rows_raw: list[dict[str, list[str]]] = []

    def flush_show():
        nonlocal rows_raw
        if name is None:
            return
        rows = []
        for raw in rows_raw:
            cells = {h: _finish_cell(h, raw.get(h, [])) for h in headers}
            rows.append(Row(cells=cells, lines={k: list(v) for k, v in raw.items()}))
        shows.append(Show(name=name, rating=rating, rows=rows))
        rows_raw = []

    for line in text.splitlines():
        if line.startswith("NAME:"):
            flush_show()
            name, rating, cur = line[5:].strip(), None, None
            continue
        if name is None:
            continue
        if line.startswith("RATING:"):
            m = re.match(r"RATING:\s*([\d.]+)", line)
            rating = float(m.group(1)) if m else None
            continue
        if line.startswith("+"):
            cur = None
            continue
        if not line.strip().startswith("|"):
            continue
        if line.startswith("| Installment"):
            headers = [c.strip() for c in line.strip()[1:-1].split("|")]
            continue
        cells = split_row(line, headers)
        if cur is None:                       # first physical line of a logical row
            cur = {h: [] for h in headers}
            rows_raw.append(cur)
        for h, c in zip(headers, cells):
            if c:
                cur[h].append(c)
    flush_show()
    return shows


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- single cells
def parse_ratings(text: str) -> dict:
    m = re.match(r"^\s*([\d.]+),\s*\[([^\]]*)\]\s*(?:\+-([\d.]+)p)?", text or "")
    if m:
        return {"avg": _f(m.group(1)), "scores": [float(x) for x in m.group(2).split(",") if x.strip()],
                "deviation": _f(m.group(3))}
    m = re.match(r"^\s*([\d.]+)\s*/\s*10", text or "")
    return {"avg": _f(m.group(1)) if m else None, "scores": [], "deviation": None}


_SCENE = re.compile(r"(?P<tag>s\d+p\d+|s\d+|ova\d+|mov\d+)?e(?P<ep>\d+)\s*-\s*(?P<time>[\d:]+)(?:\s*\{(?P<grade>[^}]*)\})?", re.I)


def parse_scenes(text: str) -> list[dict]:
    return [{"tag": m.group("tag"), "ep": int(m.group("ep")), "time": m.group("time"), "grade": m.group("grade")}
            for m in _SCENE.finditer(text or "")]


_ARC = re.compile(r"^===\s*(.+?)\s*\((\d+)\s*-\s*(\d+)\)\s*:\s*([\d.]+)\s*/\s*10\s*\(AVG:\s*([\d.]+)\)\s*===")


GRADES = "C- C C+ B- B B+ A- A A+ S- S S+ S++".split()


def scene_label(tag):
    match = re.fullmatch(r"(s|mov|ova)([0-9]+)(?:p([0-9]+))?", (tag or "").lower())
    if not match:
        return None
    prefix, number, part = match.groups()
    name = {"s": "Season", "mov": "Movie", "ova": "OVA"}[prefix]
    return name + " " + number + (f" Part {part}" if part else "")


def real_arcs(cell, n, offset):
    # Global indexes first, then local. Reject estimated or overlapping groups.
    arcs, last = [], 0
    for line in cell.splitlines():
        m = _ARC.match(line.strip())
        if not m:
            continue
        start, end = int(m[2]) - 1, int(m[3])
        if 0 <= start - offset < end - offset <= n:
            start, end = start - offset, end - offset
        if not last <= start < end <= n:
            return []
        if end - start >= 2:
            arcs.append(dict(start=start, length=end - start))
        last = end
    return arcs


def parse_database(path):
    records = []
    for series in parse_text(path.read_text(encoding="utf-8-sig")):
        scenes = parse_scenes(series.average.cells.get("Favourite Scenes", "")) if series.average else []
        offset = 0
        for row in series.installments:
            scores = parse_ratings(row.cells["Ratings"])["scores"]
            scores = [int(v) if v.is_integer() else v for v in scores]
            season = row.installment
            highest = {}
            for sc in scenes:
                mark = (sc["grade"] or "").strip().upper()
                if scene_label(sc["tag"]) == season and mark in GRADES:
                    highest[sc["ep"]] = max(highest.get(sc["ep"], -1), GRADES.index(mark))
            visible = [dict(idx=i, grade=GRADES[highest[i+1]], s=value)
                       for i, value in enumerate(scores) if i+1 in highest]
            total = int(row.cells["Episodes"])
            records.append(dict(name=series.name, title=series.title, season=season,
                id=series.title + " " + season.replace("Season ", "S"),
                dropped=series.dropped, unfinished=series.dropped or total > len(scores),
                n=len(scores), scores=scores, official=row.score, scenes=visible,
                validArcs=real_arcs(row.cells.get("Arcs", ""), len(scores), offset)))
            offset += total
    if not records:
        raise ValueError("No installments detected. Check the ASCII grid and file encoding.")
    return records

# 2. Common statistics and the first draft.
# M = mean, S = population standard deviation, A = mean absolute change,
# O/C/E = opening, middle and ending means. k = length of each edge.
# b is the number of earlier episodes. Intervals use Python's [start, stop).
# Each rule is (base points, ceiling, weights adding to 100).


def mean(x):
    return sum(x) / len(x)

def moves(x):
    return [v - u for u, v in zip(x, x[1:])]

def movement(x):
    return mean(list(map(abs, moves(x))))

def corr(x):
    n = len(x)
    return sum(((i - (n - 1) / 2) * v for i, v in enumerate(x))) / (n * math.sqrt((n * n - 1) / 12) * sd(x)) if sd(x) > 0 else 0

def up(x, a, b):
    return min(1, max(0, (x - a) / (b - a)))

def down(x, a, b):
    return 1 - up(x, a, b)

names = [
    '',  # 00 
    'Gentle Rise',  # 01 Gentle Rise
    'Gentle Fade',  # 02 Gentle Fade
    'Slow Burn',  # 03 Slow Burn
    'Long Goodbye',  # 04 Long Goodbye
    'Second Wind',  # 05 Second Wind
    'Late Bloomer',  # 06 Late Bloomer
    'False Dawn',  # 07 False Dawn
    'The Collapse',  # 08 The Collapse
    'Late Fade',  # 09 Late Fade
    'Staircase',  # 10 Staircase
    'Reverse Staircase',  # 11 Reverse Staircase
    'Final Boss',  # 12 Final Boss
    'Shooting Star',  # 13 Shooting Star
    'Twin Peaks',  # 14 Twin Peaks
    'Mountain Range',  # 15 Mountain Range
    'The Landmine',  # 16 The Landmine
    'The Phoenix',  # 17 The Phoenix
    'Midseason Abyss',  # 18 Midseason Abyss
    'Heart Monitor',  # 19 Heart Monitor
    'Sawtooth',  # 20 Sawtooth
    'Fortress',  # 21 Fortress
    'Flatline',  # 22 Flatline
    'Strong Run',  # 23 Strong Run
    'Mixed run',  # 24 Mixed run
]

rules = [
    None,  # 00 
    (35, 85, [45, 35, 20]),  # 01 Gentle Rise
    (35, 85, [45, 35, 20]),  # 02 Gentle Fade
    (35, 85, [45, 35, 20]),  # 03 Slow Burn
    (35, 85, [45, 35, 20]),  # 04 Long Goodbye
    (50, 95, [30, 20, 25, 25]),  # 05 Second Wind
    (50, 95, [30, 25, 30, 15]),  # 06 Late Bloomer
    (50, 95, [30, 25, 30, 15]),  # 07 False Dawn
    (50, 95, [25, 15, 20, 25, 15]),  # 08 The Collapse
    (45, 90, [35, 30, 20, 15]),  # 09 Late Fade
    (55, 100, [35, 30, 25, 10]),  # 10 Staircase
    (55, 100, [35, 30, 25, 10]),  # 11 Reverse Staircase
    (50, 100, [45, 30, 25]),  # 12 Final Boss
    (45, 95, [30, 20, 30, 20]),  # 13 Shooting Star
    (50, 100, [25, 20, 15, 20, 10, 10]),  # 14 Twin Peaks
    (50, 95, [20, 30, 30, 20]),  # 15 Mountain Range
    (50, 100, [35, 30, 20, 15]),  # 16 The Landmine
    (50, 100, [30, 25, 25, 20]),  # 17 The Phoenix
    (45, 95, [45, 25, 30]),  # 18 Midseason Abyss
    (45, 100, [30, 35, 15, 20]),  # 19 Heart Monitor
    (50, 100, [35, 20, 25, 20]),  # 20 Sawtooth
    (45, 90, [50, 25, 25]),  # 21 Fortress
    (45, 90, [50, 25, 25]),  # 22 Flatline
]

eps = 1e-10

def calc(x, full=True, mode='', verbose=False):
    """Compute the underlying run statistics, every eligible break, and Draft 1 results."""
    n = len(x)
    M = mean(x)
    S = sd(x)
    A = movement(x)
    r = corr(x)
    k = max(2, int(n / 4 + 0.5))
    O = mean(x[:k])
    E = mean(x[-k:])
    C = mean(x[k:-k])
    G = abs(E - O)
    sign = 1 if E > O else -1
    sst = S * S * n
    matches = []
    splits = []

    def add(id, cs, qty=n, b=0, **kw):
        l, h, w = rules[id]
        assert len(w) == len(cs) and sum(w) == 100 and all((-eps <= c <= 1 + eps for c in cs))
        pts = l + (h - l) * sum((v * u for v, u in zip(w, cs))) / 100
        matches.append(dict(id=id, name=names[id], pts=pts, cs=cs, qty=qty, b=b, **kw))
    for b in range(2, n - 1):
        a = x[:b]
        z = x[b:]
        u = mean(a)
        v = mean(z)
        g = abs(v - u)
        s = 1 if v > u else -1
        j = s * (z[0] - a[-1])
        d = s * (z[0] - median(a[-3:]))
        A0 = movement(a)
        fit = b * (n - b) * g * g / n / sst if sst else 0
        t = (len(z) + (1 if mode == 'ceil' else 0)) // 2
        flat = len(z) >= 4 and abs(mean(z[:t]) - mean(z[t:])) < 0.25 - eps
        left = sum((s * (v - y) >= 0.5 - eps for y in a))
        right = sum((s * (y - u) >= 0.5 - eps for y in z))
        p = min(left / b, right / (n - b))
        ok = min(left, right) >= 2 and p >= 0.5 and (s == 1 or right * 3 >= 2 * (n - b) or (mode == 'relax' and 3 * b < 2 * n))
        splits.append(dict(b=b, u=u, v=v, g=g, j=j, d=d, A0=A0, fit=fit, flat=flat, left=left, right=right, p=p, ok=ok, s=s))
    best = max(splits, key=lambda y: y['fit'])
    veto = [q['b'] for q in splits if q['s'] == sign and q['flat'] and (q['fit'] - r * r >= 0.1 - eps) and (mode != 'best' or q == best) and (mode != 'abrupt' or (q['j'] >= 0.75 and q['d'] >= 0.5))]
    dist = 2 * min(abs(C - O), abs(E - C)) / G if G else 0
    tr = G >= 0.75 - eps and min(sign * (C - O), sign * (E - C)) >= 0.15 * G - eps and (sign * r >= 0.45 - eps)
    if tr and (not veto or mode == 'noveto'):
        add(1 + int(sign < 0) + 2 * int(G > (4 / 3 if mode == 'third' else 1.33) + eps), [up(G, 0.75, 3), up(abs(r), 0.45, 1), dist])
    for q in splits:
        b = q['b']
        p = q['p']
        g = q['g']
        j = q['j']
        d = q['d']
        A0 = q['A0']
        fit = q['fit']
        s = q['s']
        u = q['u']
        if not q['ok'] or (mode != 'loose' and (j < 0 or d < 0)):
            continue
        P = up(p, 0.5, 1)
        gap = up(g, 1, 2.75)
        big = up(g, 1.25, 3)
        qty = q['left'] + q['right']
        if s == 1 and g >= 1 - eps:
            if 3 * b < 2 * n and j >= 0.75 and (d >= 0.5) and (E >= u + 0.5 - eps):
                add(5, [gap, up(j, 0.75, 3), P, fit], qty, b)
            if 3 * b >= 2 * n and E - max(O, C) >= 0.75 - eps:
                add(6, [gap, up(E - max(O, C), 0.75, 2.5), P, fit], qty, b)
        if s == -1:
            if 3 * b <= n and g >= 1 - eps and (O - max(E, C) >= 0.75 - eps):
                add(7, [gap, up(O - max(E, C), 0.75, 2.5), P, fit], qty, b)
            if g >= 1.25 - eps:
                if 3 * b > n and j >= 1.25 and (d >= 0.5):
                    add(8, [big, up(j, 1.25, 3.5), up(d, 0.5, 3), P, up(min(j, d) - A0, 0, 2)], qty, b)
                if 3 * b >= 2 * n and C >= O - 0.5 - eps and (C - E >= 0.75 - eps):
                    add(9, [big, P, down(abs(O - C), 0, 1.25), fit], qty, b)
    drops = [q['b'] for q in matches if q['id'] == 8 and (3 * q['b'] >= 2 * n or mode == 'all8')]
    suppressed = [q for q in matches if q['id'] == 9 and drops and (mode != 'same' or q['b'] in drops)]
    matches = [q for q in matches if q not in suppressed]
    if full:
        other(x, n, k, O, C, E, M, S, A, r, sst, splits, add, mode)
    matches.sort(key=lambda y: (-y['pts'], -y['qty'], y['id'], y['b']))
    top = {}
    for y in matches:
        top.setdefault(y['id'], y)
    if not top:
        top[0] = dict(id=0, name=fnames[fb(x, False)], pts=0, b=0)
    return dict(M=M, S=S, A=A, r=r, k=k, O=O, C=C, E=E, G=G, dist=dist, tr=tr, veto=veto, splits=splits, new=list(top.values()), all=matches, sup=suppressed)

# A10–A22: stable levels, finale, local peaks, troughs, oscillations and flat runs.
def other(x, n, k, O, C, E, M, S, A, r, sst, splits, add, mode):
    L = max(2, math.ceil(0.16 * n))
    F = max([r * r] + [q['fit'] for q in splits if L <= q['b'] <= n - L])

    def steps(i, levels, delta, ss, sgn):
        for b in range(i + L, n + 1):
            if n - L < b < n:
                continue
            t = x[i:b]
            m = mean(t)
            dev = sd(t)
            if dev > 0.8 + eps:
                continue
            diff = m - levels[-1][1] if levels else 0
            if levels and (abs(diff) < 1.25 - eps or sgn * diff < 0):
                continue
            nl = levels + [(b, m, dev)]
            ds = delta + ([abs(diff)] if levels else [])
            err = ss + len(t) * dev ** 2
            if b < n:
                steps(b, nl, ds, err, diff)
            elif len(nl) >= 3:
                R = 1 - err / sst
                imp = (R - F) / (1 - F)
                if R - F >= 0.1 - eps or imp >= 0.4 - eps:
                    add(10 if diff > 0 else 11, [up(imp, 0, 1), up(min(ds), 1.25, 2.5), down(max((y[2] for y in nl)), 0, 0.8), min(ds) / max(ds)], levels=nl)
    if F < 1 - eps and S > 0:
        steps(0, [], [], 0, 0)
    a = movement(x[:-1])
    v = x[-1] - max(x[:-1])
    lift = x[-1] - mean(x[:-1])
    if lift > 1.55 + eps and v > max(0.75, 1.25 * a) + eps:
        add(12, [up(v, 0.75, 3), up(lift, 1.55, 4), up(v - 1.25 * a, 0, 2)])
    K = min(7.5, median(x))
    groups = []
    i = 0
    while i < n:
        if x[i] <= K:
            i += 1
            continue
        j = i + 1
        while j < n and x[j] > K:
            j += 1
        t = x[i:j]
        sur = sum(t) - len(t) * K
        if len(t) >= 2 and mean(t) >= M + 0.75 - eps and (sur >= 1.5 - eps):
            groups.append((i, j, mean(t), sur, max(t)))
        i = j

    def valley(p, q):
        l, h = sorted([p, q])
        return min(l[2], h[2]) - mean(x[l[1]:h[0]])
    peaks = []
    for p in sorted(groups, key=lambda q: -q[3]):
        prior = [q for q in peaks if q[0] < p[0]]
        after = [q for q in peaks if q[0] > p[0]]
        if (not prior or valley(p, max(prior)) >= 1 - eps) and (not after or valley(p, min(after)) >= 1 - eps):
            peaks.append(p)
    if len(peaks) == 1:
        i, j, m, su, mx = peaks[0]
        if i > 0 and j < n and (m - max(O, E) >= 0.6 - eps):
            add(13, [up(m - M, 0.75, 2.5), up(m - max(O, E), 0.6, 2.5), 1, down(sd(x[:i] + x[j:]), 0.5, 1.75)], j - i, peaks=peaks)
    if len(peaks) >= 2:
        l, h = sorted(peaks[:2])
        weak = min(peaks[:2], key=lambda y: y[2])
        w = weak[2]
        rivals = [p for p in peaks[2:] if p[2] >= w - 0.5 - eps and p[3] >= weak[3] / 2 - eps]
        if rivals:
            ps = sorted([l, h] + rivals)
            qty = sum((q[1] - q[0] for q in ps))
            add(15, [up(len(ps), 2, 5), up(median((q[2] for q in ps)) - M, 0.75, 2), up(mean([valley(p, q) for p, q in zip(ps, ps[1:])]), 1, 3), up(qty / n, 0.15, 0.6)], qty, peaks=ps)
        elif (l[0] > 0 or h[1] < n) and valley(l, h) >= 1 - eps:
            outside = x[:l[0]] + x[l[1]:h[0]] + x[h[1]:]
            qty = n - len(outside)
            add(14, [up(valley(l, h), 1, 3), down(abs(l[2] - h[2]), 0, 2), up(w - M, 0.75, 2), 1 if len(peaks) == 2 else up(w - peaks[2][2], 0, 1.5), up(min(l[4], h[4]) - max(outside), 0, 0.75), up(qty / n, 0.1, 0.5)], qty, peaks=peaks)
    i = x.index(min(x))
    t = x[:i] + x[i + 1:]
    m = median(t)
    defi = m - x[i]
    gap = min(t) - x[i]
    land = pho = False
    if i and i < n - 1 and (sd(t) <= 0.75 + eps) and (defi >= 2.5 - eps) and (gap >= 1.5 - eps):
        dev = max(abs(x[i - 1] - m), abs(x[i + 1] - m))
        if dev <= 1 + eps:
            add(16, [up(defi, 2.5, 5), down(sd(t), 0, 0.75), up(gap, 1.5, 4), down(dev, 0, 1)])
            land = True
    dep = min(O, E) - C
    if dep >= 0.75 - eps:
        m, i = min((((x[i - 1] + x[i]) / 2, i) for i in range(k + 1, n - k)))
        a = x[:i]
        z = x[i:]
        d = min(O, E) - m
        if abs(a[-1] - z[0]) <= 0.75 and d >= 1.5 - eps and (E >= O - 1 - eps) and (sum((y <= -0.5 for y in moves(a))) >= 2) and (sum((y >= 0.5 for y in moves(z))) >= 2) and (corr(a) <= -0.7 + eps) and (corr(z) >= 0.7 - eps):
            add(17, [up(d, 1.5, 4), up(-corr(a), 0.7, 1), up(corr(z), 0.7, 1), up(E - O, -1, 0)])
            pho = True
        count = sum((v <= min(O, E) - 0.75 + eps for v in x[k:-k]))
        if count >= 2 and (not land) and (not pho):
            add(18, [up(dep, 0.75, 3), down(abs(O - E), 0, 2), count / (n - 2 * k)], count)
    ds = moves(x)
    leg = []
    tot = 0
    last = -1
    for i, y in enumerate(ds):
        if abs(y) < 0.75:
            continue
        tot += 1
        if leg and y * leg[-1][0] > 0:
            leg[-1][0] += y
            leg[-1][1] += i - last
        else:
            leg.append([y, 1 if mode == 'speed' else i - last])
        last = i
    rev = len(leg) - 1
    rate = rev / max(1, n - 2 if mode == 'denom' else tot - 1)
    cov = tot / (n - 1)
    if rev >= 3 and rate >= 0.55 - eps and (cov >= 0.6 - eps) and (A > 1.14 + eps):
        sev = mean([min(3, abs(a[0]), abs(b[0])) for a, b in zip(leg, leg[1:])])
        speed = mean([1 / max(a[1], b[1]) for a, b in zip(leg, leg[1:])])
        add(19, [up(rate, 0.55, 1), up(sev, 0.75, 3), speed, cov], tot, rev=rev, rate=rate)
    hits = set()
    climb = []
    crash = []
    for i, y in enumerate(ds):
        if y > -1.25:
            continue
        j = i
        while j and ds[j - 1] >= 0.5:
            j -= 1
        if i - j >= 2:
            hits.update(range(j, i + 2))
            climb.append(x[i] - x[j])
            crash.append(-y)
    if len(climb) >= 2 and 3 * len(hits) >= n:
        add(20, [len(hits) / n, up(mean(climb), 1, 3), up(mean(crash), 1.25, 3.5), up(len(climb) / n, 0, 0.25)], len(hits))
    if S < 0.52 - eps or (M >= 7.75 - eps and min(x) >= M - 1 - eps and (A <= 0.73 + eps)):
        add(21 if M >= 7.75 else 22, [down(S, 0, 0.75), down(A, 0, 0.95), down(M - min(x), 0, 1.5)])


def fmt(v, p=3):
    return f'{v:.{p}f}'.rstrip('0').rstrip('.').replace('-', '−')

def perc(v):
    return f'{100 * v:.1f}%'

def ep(i):
    return f'E{i:02d}'

def ran(i, j):
    return ep(i) + '–' + ep(j) if j != i else ep(i)

def aid(t):
    return f'A{t:02d}'

def peaklabel(p):
    return ran(p[0] + 1, p[1])

def span(q):
    a = q['id']
    if 5 <= a <= 9:
        return 'After ' + ep(q['b'])
    if a in (10, 11):
        return 'Breaks after ' + ', '.join((ep(r[0]) for r in q['levels'][:-1]))
    if a in (13, 14, 15):
        return ', '.join((peaklabel(p) for p in sorted(q['peaks'][:2] if a == 14 else q['peaks'])))
    if a == 19:
        return str(q['rev']) + ' reversals'
    if a == 20:
        return 'Repeated climbs'
    if a == 18:
        return 'Middle vs. ends'
    if not a:
        return 'No primary match'
    return 'Whole run'

def beats(x):
    leg = []
    tot = 0
    last = -1
    for i, y in enumerate(moves(x)):
        if abs(y) < 0.75:
            continue
        tot += 1
        if leg and y * leg[-1][0] > 0:
            leg[-1][0] += y
            leg[-1][1] += i - last
        else:
            leg.append([y, i - last])
        last = i
    rev = max(0, len(leg) - 1)
    rate = rev / max(1, tot - 1)
    cov = tot / (len(x) - 1)
    sev = mean([min(3, abs(a[0]), abs(b[0])) for a, b in zip(leg, leg[1:])]) if rev else 0
    speed = mean([1 / max(a[1], b[1]) for a, b in zip(leg, leg[1:])]) if rev else 0
    return (tot, rev, rate, cov, sev, speed)

def F(v):
    return str(Decimal(str(v)).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)).rstrip('0').rstrip('.')

def short(i):
    return data[i]['id'].replace('The Melancholy of Haruhi Suzumiya', 'Haruhi Suzumiya').replace('Yahari Ore no Seishun Rabukome wa Machigatteiru', 'Oregairu').replace('The Wrong Way to Use Healing Magic', 'Healing Magic').replace('Akashic Records of Bastard Magic Instructor', 'Akashic Records').replace('The Vampire Dies In No Time', 'The Vampire Dies').replace('Cyberpunk: Edgerunners', 'Cyberpunk').replace('Meiji Gekken: 1874', 'Meiji Gekken').replace('I May Be A Guild Receptionist...', 'Guild Receptionist')

def grade(q):
    return f"{q['pts']:.2f}" if q['id'] else '—'


# 3. Secondary traits, fallbacks and series-level comparisons.


tnames = ['', 'Scene Merchant', 'Clutch Finisher', 'Glass Cannon', 'Pilot Merchant', 'Comfort Watch', 'All Killer', 'Carried by Peaks', 'Stronger Together', 'Sequel Syndrome', 'Post-climax Hangover', 'Big Swings', 'Bottle Specialist', 'Anthology', 'Go Big or Go Home', 'Death Throes', 'Chaotic Opening', 'Chaotic Finish']

fnames = ['Empty state', 'Too Early to Call', 'Simply good', 'Simply average', 'Simply bad']

def fb(x, win):
    if len(x) == 0:
        return 0
    if len(x) < 6:
        return 1
    if win:
        return None
    return 2 if mean(x) >= 8 else 3 if mean(x) >= 5 else 4

def ftext(s):
    a = fb(s['scores'], s['all'])
    return 'No fallback. A primary pattern wins.' if a == None else f"F0{a} {fnames[a]}. No primary winner. Mean {fmt(s['M'], 4)} " + {2: 'is at least 8.', 3: 'is at least 5 and below 8.', 4: 'is below 5.'}[a]

def fid(i):
    return f'T{i:02d}'

def gradeid(label):
    return next((j for j in range(1, 18) if tnames[j].lower() == label.lower()))

def pctile(x, p):
    o = sorted(x)
    pos = (len(o) - 1) * p
    j = int(pos)
    return o[j] + (pos - j) * (o[min(j + 1, len(x) - 1)] - o[j])

def both(title):
    z = bytitle[title]
    ms = [mean(y['scores']) for y in z]
    if len(z) < 3:
        return (False, f'{len(z)} nonempty installment' + ('s' if len(z) > 1 else '') + '. Needs ≥3 in combined view.')
    end = ms[0] - ms[-1]
    ok = all((t < -0.1 - eps for t in moves(ms))) and end >= 1 - eps
    return (ok, ' → '.join((fmt(v) for v in ms)) + f'. First minus last {fmt(end)}. Each must drop >0.10, total ≥1.')

def swings(x):
    out = []
    i = 0
    while i < len(x) - 1:
        if x[i + 1] >= x[i]:
            i += 1
            continue
        j = i
        while j < len(x) - 1 and x[j + 1] <= x[j]:
            j += 1
        if x[i] - x[j] >= 0.75 - eps:
            out.append((i, j, x[i], x[j], x[i] - x[j]))
        i = j
    return out

def death(x, k):
    n = len(x)
    start = n - int(n / 3 + 0.5)
    ds = swings(x)
    selected = []
    for j in range(2, len(ds)):
        a, b, c = ds[j - 2:j + 1]
        if c[1] < start:
            continue
        selected = [a, b, c]
        if a[2] > b[2] > c[2] and a[3] < b[3] < c[3] and (a[4] > b[4] > c[4]) and (c[4] <= a[4] / 2 + eps) and ((c[2] + c[3]) / 2 <= mean(x[:k]) - 1 + eps):
            return (True, 'Drops ' + ', '.join((fmt(r[4]) for r in selected)) + f'. Highs fall, lows rise. Final midpoint {fmt((c[2] + c[3]) / 2)} vs. opening {fmt(mean(x[:k]))}. Last drop ≤half the first.')
    if not selected:
        return (False, f'{len(ds)} drops ≥0.75. Need three in sequence with the third low in the final third.')
    return (False, 'No qualifying triple. Last sizes ' + ', '.join((fmt(r[4]) for r in selected)) + '. Need falling highs, rising lows, last ≤half first and final midpoint ≥1 below opening.')

def seriesrecord(i):
    s = data[i]
    e = eligible[i]
    x = s['scores']
    assert x == e['scores']
    n = len(x)
    M = s['M']
    A = s['A']
    S = s['S']
    k = s['k']
    out = {}

    def record(a, ok, txt):
        out[a] = ('Yes' if ok else 'No', txt)
    scenes = [q for q in e['scenes'] if q['grade'] in ('S-', 'S', 'S+', 'S++')]
    hot = [q for q in scenes if q['s'] < M - 0.5 - eps]
    record(1, bool(hot), f'Needs a visible S− or better scene below {fmt(M - 0.5, 4)} (mean − 0.50). ' + (', '.join((f"{ep(z['idx'] + 1)} {z['grade']} at {fmt(z['s'])}" for z in scenes)) + '.' if scenes else 'No such grade recorded.'))
    arcs = [(a['start'], x[a['start']:a['start'] + a['length']]) for a in e['validArcs']]
    nc = len(arcs)
    shifts = [(j + len(z), z[-1] - mean(z[:-1])) for j, z in arcs]
    for a, direction in [(2, 1), (12, -1)]:
        good = [ep(b) for b, d in shifts if direction * d >= 0.75 - eps]
        record(a, nc >= 3 and len(good) * 3 >= nc * 2, f'{len(good)}/{nc} arc endings' + (' (' + ', '.join(good) + ')' if good else '') + (' beat' if a == 2 else ' trail') + ' their prior arc mean by ≥0.75. Need ≥3 arcs, ≥⅔ passing.' if nc else 'No valid multi-score arcs. Needs ≥3 real arcs, with ≥⅔ ending ≥0.75 ' + ('above' if a == 2 else 'below') + ' prior arc mean.')
    l = pctile(x, 0.1)
    h = pctile(x, 0.9)
    record(3, h >= 9 - eps and l < M - 1.3 - eps and (S > 1 + eps), f'90th percentile {fmt(h)} (need ≥9), 10th {fmt(l)} (need <{fmt(M - 1.3, 4)}, mean − 1.30), spread {fmt(S, 4)} (need >1).')
    gap = x[0] - mean(x[1:])
    record(4, x[0] == max(x) and gap > 1.5 + eps, f'Premiere {fmt(x[0])} must equal maximum {fmt(max(x))}. Its lead over all later scores’ mean is {fmt(gap, 4)} (need >1.50).')
    record(5, A <= 0.73 + eps and S < 1 - eps, f'Average absolute move {fmt(A, 4)} (need ≤0.73). Population spread {fmt(S, 4)} (need <1).')
    peers = [q['M'] for q in data if q['name'] != s['name'] and (not q['dropped'])]
    cutoff = pctile(peers, 0.75) if len(peers) >= 8 else 8
    hits = sum((z >= cutoff - eps for z in x))
    record(6, hits * 5 >= 4 * n, f'{hits}/{n} scores ({perc(hits / n)}) reach {fmt(cutoff, 5)}, the 75th percentile of {len(peers)} other eligible installment means. Need ≥80%.')
    cap = max(1, int(n / 8 + 0.5))
    drop = sorted([v for v in x if v >= max(x) - 0.5 - eps], reverse=True)[:cap]
    rest = sorted(x)[:-len(drop)]
    loss = M - mean(rest)
    bound = drop[-1]
    partial = x.count(bound) > drop.count(bound)
    trim = ', '.join((fmt(t) for t in drop)) if not partial else ', '.join([fmt(t) for t in drop if t > bound] + [f'{drop.count(bound)} of {x.count(bound)} tied at {fmt(bound)}'])
    record(7, loss >= 0.4 - eps, f'Remove {trim} (within 0.50 of best, cap {cap}). Mean {fmt(M, 4)} → {fmt(mean(rest), 4)}. Loss {fmt(loss, 4)} needs ≥0.40.')
    official = e['official']
    record(8, official != None and official - M >= 1 - eps, f'Official score {fmt(official)} minus episode mean {fmt(M, 5)} = {fmt(official - M, 5)}. Need ≥1.00.' if official != None else 'No numeric official score.')
    out[9] = ('Combined', both(s['title'])[1] + ' ' + ('Passes for the title.' if both(s['title'])[0] else ''))
    falls = [ep(j + 1) for j, y in enumerate(moves(x)) if x[j] >= M + 1 - eps and y <= -1.5 + eps]
    record(10, len(falls) >= 2, f'Count {len(falls)}. Need ≥2 scores of at least {fmt(M + 1, 4)} (mean + 1) followed by a fall ≥1.50.' + (' Starts at ' + ', '.join(falls) + '.' if falls else ''))
    total, rev, rate, *_ = beats(x)
    record(11, A > 1.425 + eps and rate < 0.5 - eps, f'Average move {fmt(A, 4)} (need >1.425). {rev} reversals among {total} moves ≥0.75, rate {perc(rate)} (need <50%).')
    if nc >= 3:
        flat = [v for j, z in arcs for v in z]
        sw = sd([mean(z) for j, z in arcs for v in z])
        sc = sd(flat)
        record(13, sw > 0.8 + eps and sw > 0.8 * sc + eps, f'{nc} arcs. Length-weighted spread of arc means {fmt(sw, 4)} must beat 0.80 and {fmt(0.8 * sc, 4)} (80% of covered score spread).')
    else:
        record(13, False, f'Valid arcs {nc}. Need ≥3 before comparing the spread of arc means with the spread of covered scores.')
    nine = sum((z >= 9 for z in x))
    ten = x.count(10)
    record(14, nine >= 4 and ten >= 3 and (2 * ten >= nine), f'Scores ≥9 total {nine}, including {ten} tens. Need ≥4 at 9+, ≥3 tens and ≥50% tens among 9+ scores.')
    record(15, *death(x, k))
    w = int(n / 3 + 0.5)
    for a in [16, 17]:
        start = a == 16
        z = x[:w] if start else x[-w:]
        other = x[w:] if start else x[:-w]
        local = movement(z)
        rem = movement(other)
        turns = beats(z)[1]
        record(a, min(len(z), len(other)) >= 4 and local >= 1.14 - eps and (local >= rem * 1.5 - eps) and (turns >= 2) and (start or not s['unfinished']), f'{w} and {n - w} scores. Both parts need ≥4.' if w < 4 else f'{(ran(1, w) if start else ran(n - w + 1, n))} average move {fmt(local, 4)} needs ≥1.14 and ≥{fmt(rem * 1.5, 4)} (1.5 × rest). {turns} turns, need ≥2.')
    assert len(out) == 17
    return out

def passed(i):
    return {a for a, (ok, txt) in results[i].items() if ok == 'Yes'}


def initialize(records, *, landmine_share=.20):
    """Set up reference populations and recompute all inputs to both trials."""
    global data, eligible, bytitle, order, results, metadata
    metadata = records
    eligible = [s for s in records if s["n"] >= 6]
    bytitle = defaultdict(list)
    for r in records:
        if r["n"] != len(r["scores"]):
            raise ValueError("Inconsistent episode count for " + r["id"])
        if r["n"]:
            bytitle[r["title"]].append(r)
    data = [dict(s, **calc(s["scores"])) for s in eligible]
    for s in data:
        s["landmine"] = max(land(s["scores"], landmine_share), key=lambda q: (q["pts"], q["qty"]), default=None)
    order = sorted(range(len(data)), key=lambda i: (
        short(i).split(" S1")[0].split(" S2")[0].split(" S3")[0].replace(" Movie 1", "").lower(),
        data[i]["season"].startswith("Movie"), data[i]["season"]))
    results = [seriesrecord(i) for i in range(len(data))]


# 4. Shape detectors and scoring adjustments.
def peak_adjustment(excess):
    """Points for the weakest selected peak's margin above the height cutoff."""
    return 10 * up(excess, 0, 2) - 5 * down(excess, 0, 0.25)


FADE_MODES = ('reweighted', 'subtract', 'signed', 'bands')


def fade_decline(gap):
    """Raw bands, before moving five positive points to fit."""
    cents = math.floor(gap * 100 + 0.5 + eps)
    # Bridge the unspecified interval between the last two bands.
    if 177 < cents < 200:
        return -9.5 - (cents - 177) * 5.5 / 23
    for threshold, points in ((200, -15), (162, -9.5), (146, -4), (130, 4),
                              (117, 9.5), (94, 15.75), (75, 9.5)):
        if cents >= threshold:
            return points
    return 0


def fade_split(q, n, minimum_gap):
    return (3 * q['b'] >= 2 * n and q['ok'] and q['s'] == -1
            and q['g'] >= minimum_gap - eps and min(q['j'], q['d']) >= 0)


def late_fade(q, opening, middle, mode='reweighted'):
    """Score a late split. The two consistency tests are independent alternatives."""
    if mode not in FADE_MODES:
        raise ValueError(f"Unknown Late Fade mode {mode!r}")
    _, support, stability, fit = fade_components(q, opening, middle)
    band = fade_decline(q['g'])
    decline = band if mode == 'bands' or band <= 0 else band * (10.75 / 15.75)
    consistency = 13.05 * stability
    if mode == 'subtract':
        decline -= 13.05 - consistency
    elif mode == 'signed':
        # Continue the positive slope through zero at 1.25 and stop at -13.05.
        consistency = 13.05 * max(-1, 1 - abs(opening - middle) / 1.25)
    fit_max = 6.75 if mode == 'bands' else 11.75
    parts = dict(gap_points=decline, support_points=9.45 * support,
                 stability_points=consistency, fit_points=fit_max * min(1, fit))
    return dict(id=9, b=q['b'], qty=q['left'] + q['right'], pts=45 + sum(parts.values()),
                band=band, mode=mode, **parts)


def fade_components(q, opening, middle):
    """Fractions of the available Late Fade points, in rule 9 order."""
    return (up(q['g'], 1.25, 3), up(q['p'], 0.5, 1),
            down(abs(opening - middle), 0, 1.25), q['fit'])


def collapse_support(delta):
    """Ending score minus cutoff. The new deductions start at exactly +0.50."""
    if delta >= .5 - eps:
        return interpolate(delta, ((.5, -.25), (1, -.45), (1.5, -.65), (2, -.85)))
    return interpolate(delta, ((-4, 1), (0, .5), (2, 0)))


def collapse_penalty(opening, ending):
    gap = abs(opening - ending)
    if gap >= 1.5 - eps:
        return 0
    return 15 * interpolate(gap, ((.5, 1), (.75, .8), (1, .65), (2, 0)))


def collapse_candidates(s):
    """Graded ending evidence replaces the two binary support gates."""
    for split in s['splits']:
        b = split['b']
        if (3*b <= s['n'] or split['s'] != -1 or split['g'] < 1.25 - eps
                or split['j'] < 1.25 - eps or split['d'] < .5 - eps):
            continue
        cutoff = split['u'] - .5
        ending = s['scores'][b:]
        support = [11.25 * collapse_support(v - cutoff) / len(ending) for v in ending]
        j, d = split['j'], split['d']
        margin = min(j, d) - split['A0']
        immediate = 7.5 * up(j, 1.25, 3.5)
        median_drop = 4.5 * up(d, .5, 3)
        gap = 15 * up(split['g'], 1.25, 3)
        bonus = 6.75 * up(margin, .5, 1.5)
        penalty = collapse_penalty(s['O'], s['E'])
        yield dict(id=8, name=names[8], b=b, qty=len(ending), cutoff=cutoff,
                   gap_points=gap, immediate=immediate, median_drop=median_drop,
                   crash_points=immediate+median_drop, support=support,
                   support_points=sum(support), crash_margin=margin,
                   abruptness_relative_to_normal_movement=bonus,
                   penalty=penalty, pts=50+gap+immediate+median_drop+sum(support)+bonus-penalty)


def outside_penalty(inside_low, outside_high):
    """One penalty for the strongest isolated or sustained rival outside the selected peaks."""
    if outside_high < inside_low - 1 - eps:
        return 0
    return 3 + 12 * up(outside_high, inside_low - 1, inside_low)


BETA = 'Beta Version'
C_CONTROLS = {'C1-old': 'C1', 'C2-old': 'C2', 'C3-old': 'C3'}
NO_COVERAGE = {'E0': 'D3', 'E1': 'D3', 'E2': 'D3', 'E3': 'D4', 'E4': 'D3'}
EXPERIMENTS = (BETA, 'A1', 'A2', 'A3', 'C', *C_CONTROLS, 'C1', 'C2', 'C3',
               'D', 'D1', 'D2', 'D3', 'D4', 'D4g', *NO_COVERAGE)

SD_POINTS = ((0, 7.5), (.49, 5), (.50, 5), (.66, 2.5), (.67, 2.49),
             (.88, -1), (.89, -1.01), (1.25, -3.5))
DISTANCE = ((.25, 1), (.40, .8), (.45, .65), (.50, .6), (.65, .45), (.80, .3), (1, .2))
SOFTENING = ((.25, 0), (.40, .3), (.50, .45), (.65, .6), (.80, .8), (1, 1))
EARLY_RELIEF = ((.10, .2), (.25, .3), (.40, .45), (.50, .60), (.65, .75), (.80, .9), (1, 1))


def interpolate(x, anchors):
    if x <= anchors[0][0]:
        return anchors[0][1]
    for (a, low), (b, high) in zip(anchors, anchors[1:]):
        if x <= b:
            return low + (high - low) * (x - a) / (b - a)
    return anchors[-1][1]


def alternative_penalty(gap, revised=False):
    """C1–C3 retain a two-point cost through a one-point advantage."""
    if revised and gap > .75:
        if gap > 1 + eps:
            return 0
        return interpolate(gap, ((.75, 4), (1, 2)))
    charge = 22 if gap < -.5 - eps else interpolate(gap, ((-.5, 19), (0, 16), (1, 0)))
    return min(charge, 20)  # Cap before distance scaling.


def peak_distance(p, j, n):
    """Distance from an outside episode to the nearer edge, in installment units."""
    return max(p[0] - j, j - p[1] + 1, 0) / n


def relief_factor(distance, steps, experiment):
    if experiment in ('D4', 'D4g'):
        if distance < .10 or (experiment == 'D4g' and steps < 2):
            return 0
        return interpolate(distance, EARLY_RELIEF)
    return interpolate(distance, SOFTENING)


def context_relief(x, p, outside, j, experiment):
    """Evaluate the neighborhood of this specific rival before ranking costs."""
    n = len(x)
    size = max(1, (24 * n + 50) // 100)
    a = max(0, min(n - size, j - (size - 1) // 2))
    values = [x[i] for i in outside if a <= i < a + size]
    gap = min(x[p[0]:p[1]]) - mean(values)
    points = 15 if gap >= 2.3 - eps else 10 if gap >= 1.75 - eps else 5 if gap >= 1.25 - eps else 0
    distance = peak_distance(p, j, n)
    factor = relief_factor(distance, round(distance * n), experiment)
    return dict(center=ep(j+1), window=ran(a+1, a+size), window_count=len(values),
                window_mean=mean(values), window_gap=gap, relief=points, factor=factor)


def rival_terms(x, p, j, experiment, original_sd, floor, cutoff):
    distance = peak_distance(p, j, len(x))
    low = min(x[p[0]:p[1]])
    revised = experiment in ('C1', 'C2', 'C3')
    experiment = C_CONTROLS.get(experiment, experiment)
    fee = (alternative_penalty(low - x[j], revised) if experiment.startswith('C')
           else outside_penalty(low, x[j]))
    factor = interpolate(distance, DISTANCE)
    delta = None
    edge = 0
    adjacent = j in (p[0]-1, p[1])
    if adjacent or distance < .25:
        if experiment.endswith('1'):
            factor = 3 if adjacent else 2
        elif experiment in ('A2', 'C2', 'D2', 'A3', 'C3', 'D3', 'D4', 'D4g'):
            extended = x[min(p[0], j):max(p[1], j+1)]
            delta = sd(extended) - original_sd
            if experiment.endswith('2'):
                # Literal proposal. Large disruptions keep the full baseline cost.
                factor = .5 + .5 * up(delta, 0, 1.5)
            elif adjacent and x[j] > floor and mean(extended) >= cutoff - eps:
                # Penalize trimming a continuous high run, independently of the outside gap.
                # A real valley breaks continuity and prevents the extra charge.
                edge = 15 * down(delta, .5, .75)
    return dict(j=j, score=x[j], distance=distance, fee=fee, retained=factor,
                extension_sd_change=delta, continuity=edge, before_relief=fee*factor)


def ranked_rivals(x, p, experiment, height=1):
    original_sd = sd(x[p[0]:p[1]])
    floor = min(7.5, median(x))
    cutoff = mean(x) + height
    rivals = [rival_terms(x, p, j, experiment, original_sd, floor, cutoff)
              for j in range(len(x)) if not p[0] <= j < p[1]]
    return sorted(rivals, key=lambda r: (-r['before_relief'], -r['score'], r['distance'], r['j']))


def peak_rival(x, p, outside, experiment, ranked):
    # Other selected peaks cannot compete. D re-ranks after each rival's own relief.
    best = None
    for r in ranked:
        if r['j'] not in outside:
            continue
        cost = r['before_relief']
        if best is not None and cost <= best['cost']:
            break
        info = dict(r, peak=peaklabel(p), low=min(x[p[0]:p[1]]), rival=ep(r['j']+1))
        if experiment.startswith('D'):
            ctx = context_relief(x, p, outside, r['j'], experiment)
            info.update(ctx)
            cost = max(0, cost - ctx['relief'] * ctx['factor'])
        if best is None or cost > best['cost']:
            best = dict(info, cost=cost)
    if C_CONTROLS.get(experiment, experiment) in ('A3', 'C3', 'D3', 'D4', 'D4g'):
        # Distinct from outside competition. Only the clearest omitted boundary counts.
        border = max((r for r in ranked if r['continuity'] and r['j'] in outside),
                     key=lambda r: r['continuity'], default=None)
        if border:
            best.update(continuity=border['continuity'], border=ep(border['j']+1),
                        border_sd_change=border['extension_sd_change'])
            best['cost'] += border['continuity']
    return best


def peak_uniformity(values, weight=7.5):
    if len(values) == 1:
        return 0
    return weight / 7.5 * interpolate(sd(values), SD_POINTS)


def peak_windows(x, minimum, cutoff):
    """One list per uninterrupted above-floor run, including every valid trim."""
    floor = min(7.5, median(x))
    i = 0
    while i < len(x):
        if x[i] <= floor:
            i += 1
            continue
        end = i + 1
        while end < len(x) and x[end] > floor:
            end += 1
        windows = []
        for a in range(i, end - minimum + 1):
            for b in range(a + minimum, end + 1):
                v = x[a:b]
                surplus = sum(v) - len(v) * floor
                if surplus >= 1.5 - eps and mean(v) >= cutoff - eps:
                    windows.append((a, b, mean(v), surplus, max(v)))
        if windows:
            yield windows
        i = end


def valley_depth(x, p, q):
    return min(p[2], q[2]) - mean(x[p[1]:q[0]])


def peak_sets(x, groups, start=0, selected=()):
    """Enumerate compatible sets, never splitting one uninterrupted run in two."""
    for index in range(start, len(groups)):
        for p in groups[index]:
            if selected and valley_depth(x, selected[-1], p) < 1 - eps:
                continue
            ps = selected + (p,)
            yield ps
            yield from peak_sets(x, groups, index + 1, ps)


def shape_points(s, ps):
    """Net weights after removing historical positive exclusivity terms."""
    x, n, M = s['scores'], s['n'], s['M']
    coverage = sum(b - a for a, b, *_ in ps) / n
    if len(ps) == 1:
        (a, b, m, *_), = ps
        lead = m - max(s['O'], s['E'])
        if not a or b == n or lead < .6 - eps:
            return None
        return dict(height=15 * up(m - M, .75, 2.5), ends=10 * up(lead, .6, 2.5),
                    outside_consistency=10 * down(sd(x[:a] + x[b:]), .5, 1.75))
    valleys = [valley_depth(x, p, q) for p, q in zip(ps, ps[1:])]
    if len(ps) == 2:
        p, q = ps
        if p[0] == 0 and q[1] == n:
            return None
        return dict(valley=12.5 * up(valleys[0], 1, 3), similarity=7.5 * down(abs(p[2]-q[2]), 0, 2),
                    height=7.5 * up(min(p[2], q[2]) - M, .75, 2), coverage=5 * up(coverage, .1, .5))
    ranked = sorted(ps, key=lambda p: -p[3])
    weak = min(ranked[:2], key=lambda p: p[2])
    if any(p[2] < weak[2] - .5 - eps or p[3] < weak[3] / 2 - eps for p in ranked[2:]):
        return None
    return dict(count=9 * up(len(ps), 2, 5), height=13.5 * up(median(p[2] for p in ps) - M, .75, 2),
                valley=13.5 * up(mean(valleys), 1, 3), coverage=9 * up(coverage, .15, .6))


def edge_contrast(x, p):
    """Mean of the actual boundary drops, each fully rewarded at 2.5 points."""
    a, b = p[:2]
    drops = []
    if a > 0:
        drops.append(x[a] - x[a-1])
    if b < len(x):
        drops.append(x[b-1] - x[b])
    return mean([up(d, 0, 2.5) for d in drops]) if drops else 0


def score_peaks(s, ps, height, experiment, neg, zero, credits, rivals):
    x = s['scores']
    parts = shape_points(s, ps)
    if parts is None:
        return None
    kind = min(15, 12 + len(ps))
    base, cap, _ = rules[kind]
    inside = {i for p in ps for i in range(p[0], p[1])}
    outside = [i for i in range(len(x)) if i not in inside]
    top = max(x[i] for i in outside)
    weak = min(x[i] for i in inside)
    m = min(p[2] for p in ps)
    excess = m - s['M'] - height
    parts['adjustment'] = peak_adjustment(excess)
    # Doubles move 2.5 points from between-peak agreement to within-peak SD.
    # For other counts reserve the same 2.5 from the extra height ceiling.
    within = mean([credits[p] for p in ps])
    between = parts.get('similarity', 0)
    parts['similarity'] = between + within
    if kind != 14:
        parts['adjustment'] = min(parts['adjustment'], 7.5)
    schedule = NO_COVERAGE.get(experiment, experiment)
    details = [peak_rival(x, p, outside, schedule, rivals[p]) for p in ps]
    if experiment in NO_COVERAGE:
        parts.pop('coverage', None)
        budget = {13: 0, 14: 5, 15: 9}[kind]
        if experiment in ('E1', 'E3', 'E4'):
            # E4 requires evidence of a run before rewarding its complete borders.
            parts['complete_edges'] = budget * mean([
                1 - r['continuity'] / 15 if experiment != 'E4' or p[1] - p[0] > 1 else 0
                for p, r in zip(ps, details)])
        elif experiment == 'E2':
            parts['edge_contrast'] = budget * mean([edge_contrast(x, p) for p in ps])
    deduction = mean([r['cost'] for r in details])
    if not zero or not neg:
        if kind == 13:
            parts['legacy'] = 15
        if kind == 14:
            parts['legacy'] = 10 + 5 * up(min(p[4] for p in ps) - top, 0, .75)
    if not neg:
        deduction = 15 if top >= m - 1 - eps else 0
    raw = base + sum(parts.values())
    coverage_fee = 10 if experiment not in NO_COVERAGE and 2 * len(inside) > len(x) else 0
    pts = min(cap, raw - deduction - coverage_fee)
    return dict(id=kind, qty=len(inside), pts=pts, raw=raw, peaks=ps, base=base,
                parts=parts, reg=' + '.join(map(peaklabel, ps)), weak=weak, top=top,
                height_excess=excess, height_adjustment=parts['adjustment'], weakest_mean=m,
                deduction=deduction, coverage_fee=coverage_fee, rivals=details,
                within_similarity=within, between_similarity=between)


def peak_options(s, minimum, height, experiment, neg=True, zero=True, uniformity=7.5):
    credits, rivals = {}, {}
    if experiment not in EXPERIMENTS:
        raise ValueError(f"Unknown experiment {experiment!r}. Choose from {EXPERIMENTS}.")
    groups = list(peak_windows(s['scores'], minimum, s['M'] + height))
    for windows in groups:
        for p in windows:
            credits[p] = peak_uniformity(s['scores'][p[0]:p[1]], uniformity)
            rivals[p] = ranked_rivals(s['scores'], p, NO_COVERAGE.get(experiment, experiment), height)
    sets = peak_sets(s['scores'], groups)
    for ps in sets:
        result = score_peaks(s, ps, height, experiment, neg, zero, credits, rivals)
        if result:
            yield result


def findpeaks(x, n, M, O, E, add, minimum, height=0.75):
    K = min(7.5, median(x))
    groups = []
    i = 0
    while i < n:
        if x[i] <= K:
            i += 1
            continue
        j = i + 1
        while j < n and x[j] > K:
            j += 1
        t = x[i:j]
        sur = sum(t) - len(t) * K
        if len(t) >= minimum and mean(t) >= M + height - eps and sur >= 1.5 - eps:
            groups.append((i, j, mean(t), sur, max(t)))
        i = j

    def valley(p, q):
        l, h = sorted([p, q])
        return min(l[2], h[2]) - mean(x[l[1]:h[0]])
    peaks = []
    for p in sorted(groups, key=lambda q: -q[3]):
        prior = [q for q in peaks if q[0] < p[0]]
        after = [q for q in peaks if q[0] > p[0]]
        if (not prior or valley(p, max(prior)) >= 1 - eps) and (not after or valley(p, min(after)) >= 1 - eps):
            peaks.append(p)
    if len(peaks) == 1:
        i, j, m, su, mx = peaks[0]
        if i > 0 and j < n and (m - max(O, E) >= 0.6 - eps):
            add(13, [up(m - M, 0.75, 2.5), up(m - max(O, E), 0.6, 2.5), 1, down(sd(x[:i] + x[j:]), 0.5, 1.75)], j - i, peaks=peaks)
    if len(peaks) >= 2:
        l, h = sorted(peaks[:2])
        weak = min(peaks[:2], key=lambda y: y[2])
        w = weak[2]
        rivals = [p for p in peaks[2:] if p[2] >= w - 0.5 - eps and p[3] >= weak[3] / 2 - eps]
        if rivals:
            ps = sorted([l, h] + rivals)
            qty = sum((q[1] - q[0] for q in ps))
            add(15, [up(len(ps), 2, 5), up(median((q[2] for q in ps)) - M, 0.75, 2), up(mean([valley(p, q) for p, q in zip(ps, ps[1:])]), 1, 3), up(qty / n, 0.15, 0.6)], qty, peaks=ps)
        elif (l[0] > 0 or h[1] < n) and valley(l, h) >= 1 - eps:
            outside = x[:l[0]] + x[l[1]:h[0]] + x[h[1]:]
            qty = n - len(outside)
            add(14, [up(valley(l, h), 1, 3), down(abs(l[2] - h[2]), 0, 2), up(w - M, 0.75, 2), 1 if len(peaks) == 2 else up(w - peaks[2][2], 0, 1.5), up(min(l[4], h[4]) - max(outside), 0, 0.75), up(qty / n, 0.1, 0.5)], qty, peaks=peaks)


BASE = [''] + names[1:13] + ['Singular Peak', 'Double Peak', 'Triple Peak'] + names[16:23] + ['Shooting Star', 'Death Throes']

def peakname(n):
    return (['', 'Singular', 'Double', 'Triple', 'Quadruple', 'Quintuple', 'Sextuple'][n] if n <= 6 else str(n)) + ' Peak'

def group(m):
    if m['id'] == 15:
        return peakname(len(m['peaks']))
    return BASE[m['id']]

def goodclimb(ds):
    return sum((d >= 0.75 for d in ds)) >= 2 and all((0 <= d <= 0.25 or d >= 0.75 for d in ds))

def saw2(x):
    ds = moves(x)
    covered = set()
    cy = []
    for i, v in enumerate(ds):
        if v > -1.25:
            continue
        j = i
        while j and (0 <= ds[j - 1] <= 0.25 or ds[j - 1] >= 0.75):
            j -= 1
        while j < i and ds[j] <= 0.25:
            j += 1
        if goodclimb(ds[j:i]):
            cy.append((j, i, x[i] - x[j], -v))
            covered.update(range(j, i + 2))
    return (cy, len(covered))

def star(x, minlead=0.75, edge=0.5):
    n = len(x)
    L = math.ceil(0.33 * n)
    pad = math.ceil(0.15 * n)
    best = []
    for i in range(pad, n - pad - L + 1):
        j = i + L
        m = mean(x[i:j])
        u = mean(x[:i])
        v = mean(x[j:])
        r = mean(x[:i] + x[j:])
        gap = m - max(u, v)
        g = m - r
        if gap < minlead - eps or gap <= eps:
            continue
        if edge and min(x[i] - x[i - 1], x[j - 1] - x[j]) < edge - eps:
            continue
        cover = sum((t > max(u, v) + eps for t in x[i:j])) / L
        pts = 45 + 50 * (0.5 * up(gap, 0.75, 2.5) + 0.3 * cover + 0.2 * down(sd(x[:i] + x[j:]), 0.5, 1.75))
        best.append(dict(id=23, pts=pts, qty=L, reg=ran(i + 1, j), u=u, v=v, m=m, gap=gap, cover=cover))
    return max(best, key=lambda t: t['pts'], default=None)

def legacy_land(x, relax=False):
    n = len(x)
    o = []
    for l in range(1, max(1, n // 10) + 1):
        for i in range(1, n - l):
            j = i + l
            r = x[:i] + x[j:]
            z = max(x[i:j])
            m = median(r)
            gap = min(r) - z
            d = m - z
            t = sd(r)
            h = max(abs(x[i - 1] - m), abs(x[j] - m))
            if gap >= (1.25 if relax else 1.5) - eps and d >= (2 if relax else 2.5) - eps and (t <= (0.85 if relax else 0.75) + eps) and (h <= (1.5 if relax else 1) + eps):
                pts = 50 + 50 * (0.35 * up(d, 2.5, 5) + 0.3 * down(t, 0, 0.75) + 0.2 * up(gap, 1.5, 4) + 0.15 * down(h, 0, 1))
                o.append(dict(id=16, reg=ran(i + 1, j), qty=l, pts=pts))
    return o

def landmine_retention(after):
    for floor, fraction in ((1.30, .20), (1.20, .35), (1.10, .45),
                            (1.00, .60), (.90, .75), (.80, .90)):
        if after >= floor - eps:
            return fraction
    return 1.0


def landmine_volatility(before, after, share):
    """Measure relative SD removed per fraction cut, then check the remainder."""
    reduction = (before - after) / before if before else 0
    per_share = reduction / share
    # Full credit when the percentage drop is three times the percentage cut.
    quiet = landmine_retention(after)
    return dict(removed_share=share, relative_drop=reduction, drop_per_share=per_share,
                quiet_factor=quiet, volatility_points=25 * up(per_share, 0, 3) * quiet)


def connected_penalty(share):
    if share >= .16:
        return 15
    return 10 if share >= .11 else 0


def land(x, max_share=.20):
    """Every run needs a non-dip on both sides. Charge adjacency once per season."""
    if not x:
        return []
    ranked = sorted(x)
    before = sd(ranked)
    overall = mean(ranked)
    candidates = []
    for count, (low, floor) in enumerate(zip(ranked, ranked[1:]), 1):
        if count / len(x) > max_share + eps:
            break
        if floor - low < 1.5 - eps:
            continue
        if x[0] <= low or x[-1] <= low:
            break  # Any larger low tail would still contain that endpoint.
        after = sd(ranked[count:])
        avg_dip = mean(ranked[:count])
        gap = floor - avg_dip
        depth_gap = .65 * (overall - avg_dip) + .35 * gap
        depth = 25 * up(depth_gap, 1.5, 4)
        volatility = landmine_volatility(before, after, count / len(x))
        runs = []
        for j, v in enumerate(x):
            if v <= low:
                if j == 0 or x[j-1] > low:
                    start = j
                if j == len(x)-1 or x[j+1] > low:
                    runs.append(ran(start+1, j+1))
        connected = len(runs) < count
        fee = connected_penalty(count / len(x)) if connected else 0
        candidates.append(dict(id=16, qty=count, pts=45 + depth + volatility['volatility_points'] - fee,
                               connected=connected, connected_penalty=fee,
                               reg=', '.join(runs), scores=[v for v in x if v <= low],
                               floor=floor, depth_points=depth, **volatility,
                               min_gap=floor - low, mean_gap=gap, season_gap=overall-avg_dip,
                               weighted_gap=depth_gap, sd_before=before, sd_after=after))
    return candidates


def cuts(s, z):
    x = s['scores']
    b = z['b']
    q = s['splits'][b - 2]
    u = q['u']
    v = q['v']
    previous = any((max(x[j:j + 2]) <= v + eps for j in range(b - 1)))
    rebound = x[b + 1] > u - 0.5 + eps
    rival = any((x[j] - x[j + 1] >= 2.5 - eps and max(x[j + 2:min(j + 5, b)]) >= x[j] - 0.5 - eps for j in range(b - 2)))
    return (previous, rebound, rival)

# 5. Keep the strongest instance of each rule. Priority affects display order only.
def trial(i, full=True, wind=0.2, lead=0.75, penalty=15, hm=0.4, fade=1.0, hold=True,
          relax=False, collapse=True, compress=True, star_on=True, death_on=True,
          stair=True, ab=True, *, length='12%', neg=False, cut=False, edge=0,
          quiet=False, priority=0, zero=True, height=0.75, revised=False,
          experiment=BETA, candidates=None, uniformity=7.5, fade_mode='reweighted'):
    s = data[i]
    x = s['scores']
    n = len(x)
    M = s['M']
    O = s['O']
    C = s['C']
    E = s['E']
    A = s['A']
    out = []

    def add(a, cs, qty, **kw):
        l, h, w = rules[a]
        pts = l + (h - l) * sum((v * r for v, r in zip(w, cs))) / 100
        pp = kw['peaks']
        ps = pp[:2] if a == 14 else pp
        hi = set(j for p in ps for j in range(p[0], p[1]))
        top = max(v for j, v in enumerate(x) if j not in hi)
        # Review 3 replaces positive exclusivity credit with a graduated deduction.
        if neg:
            weak = min((x[j] for j in hi))
            rivals = [j + 1 for j, v in enumerate(x) if j not in hi and v >= weak - 1 - eps]
            deduction = outside_penalty(weak, top)
            exclusion = (15 if a == 13 else 10 * cs[3] + 5 * cs[4] if a == 14 else 0) if zero else 0
            fees = deduction + 10 * (len(hi) * 2 > n) + exclusion
            out.append(dict(id=a, qty=qty, pts=min(h, pts - fees), raw=pts, **kw, reg=' + '.join((peaklabel(p) for p in sorted(ps))), rivals=rivals, weak=weak, top=top, deduction=deduction, exclusion=exclusion))
            return
        rivals = [j + 1 for j, t in enumerate(x) if j not in hi and t >= min((p[2] for p in ps)) - 1 - eps]
        fees = penalty * bool(rivals) + 10 * (len(hi) * 2 > n) if full else 0
        out.append(dict(id=a, qty=qty, pts=min(h, max(l, pts - fees)), raw=pts, **kw, reg=' + '.join((peaklabel(p) for p in sorted(ps))), rivals=rivals))
    minimum = peak_minimum(n, length)
    if revised:
        options = peak_options(s, minimum, height, experiment, neg, zero, uniformity)
        if candidates is not None:
            options = candidates[i] = list(options)
        best = max(options, key=lambda q: (q['pts'], q['qty'] if experiment not in NO_COVERAGE else 0,
                                           -q['id']), default=None)
        if best:
            out.append(best)
    else:
        findpeaks(x, n, M, O, E, add, minimum, height)
    if revised and full and collapse:
        for q in collapse_candidates(s):
            previous, rebound, rival = cuts(s, q)
            if previous or rebound:
                continue
            if rival and not cut:
                q['pts'] = max(50, q['pts'] - 15)
            out.append(q)
    for oldq in s['all']:
        q = deepcopy(oldq)
        a = q['id']
        b = q['b']
        if a in (9, 12, 13, 14, 15, 16, 20):
            continue
        if a == 5:
            if b < math.ceil(wind * n - eps):
                continue
            u = mean(x[:b])
            if full and hold and any((max(x[j:j + 2]) < u + 0.5 - eps for j in range(b, n - 1))):
                continue
        if full:
            if a == 8 and collapse:
                if revised:
                    continue
                prv, reb, riv = cuts(s, q)
                if prv or reb:
                    continue
                if riv and (not cut):
                    q['pts'] = max(50, q['pts'] - 15)
            if a == 3:
                q['pts'] = min(85, q['pts'] + 10 * max(0, (E - C) / (E - O) - 0.5) * 2)
            if a == 19:
                q['pts'] = 45 + (1 - hm) * (q['pts'] - 45) + 55 * hm * up(A, 1.14, 2.0)
            if quiet and a == 19:
                low = min(movement(x[:n // 2]), movement(x[n // 2:]))
                fee = 5 * down(low, 0, 1.14)
                q.update(low=low, fee=fee, pts=q['pts'] - fee)
            if a == 18 and ab:
                q['pts'] += 22.5 * (up(min(O, E) - C, 0.75, 2) - q['cs'][0])
        out.append(q)
    # Only the historical rules let a qualifying late Collapse veto Late Fade.
    veto_fade = not revised and any(q['id'] == 8 and 3 * q['b'] >= 2 * n for q in out)
    minimum_gap = 0.75 if revised else 1.25
    if not veto_fade and C >= O - (fade if full else 0.5) - eps and (C - E >= 0.75 - eps):
        for q in s['splits']:
            if fade_split(q, n, minimum_gap):
                if revised:
                    out.append(late_fade(q, O, C, fade_mode))
                    continue
                gap, support, stability, fit = fade_components(q, O, C)
                pts = 45 + 45 * (0.35 * gap + 0.3 * support + 0.2 * stability + 0.15 * fit)
                fade_match = dict(id=9, pts=pts, b=q['b'], qty=q['left'] + q['right'])
                out.append(fade_match)
    lift = x[-1] - mean(x[:-1])
    rec = x[-1] - max(x[:-1])
    if lift > 1.55 + eps:
        out.append(dict(id=12, pts=50 + 40 * up(lift, 1.55, 4) + 10 * up(rec, 0, 3), qty=1, reg=ep(n)))
    if not revised:
        out.extend(legacy_land(x, relax))
    cy, hits = saw2(x)
    size = n
    if compress:
        size -= sum((0 <= d <= 0.25 for d in moves(x)))
        hits -= sum((0 <= d <= 0.25 for j, k, *v in cy for d in moves(x[j:k + 1])))
    if len(cy) >= 2 and 3 * hits >= size:
        pts = 50 + 50 * (0.35 * hits / size + 0.2 * up(mean([a[2] for a in cy]), 1, 3) + 0.25 * up(mean([a[3] for a in cy]), 1.25, 3.5) + 0.2 * up(len(cy) / size, 0, 0.25))
        out.append(dict(id=20, pts=pts, qty=hits, reg=', '.join((ran(a + 1, b + 2) for a, b, *v in cy))))
    t = star(x, lead, edge)
    if star_on and t:
        out.append(t)
    if death_on and 15 in passed(i):
        a, b, c = swings(x)[-3:]
        p = 50 + 15 * (up(a[4], 0.75, 4) + up(1 - c[4] / a[4], 0.5, 1) + up(O - (c[2] + c[3]) / 2, 1, 3))
        out.append(dict(id=24, qty=6, pts=p, reg=ran(a[0] + 1, c[1] + 1)))
    out.sort(key=lambda q: (-q['pts'], -q['qty'], q['id']))
    uniq = {}
    for q in out:
        uniq.setdefault(group(q), q)
    # A specific volatility pattern within the tolerance may outrank Heart Monitor.
    if priority:
        if 'Heart Monitor' in uniq:
            hm = uniq['Heart Monitor']
            near = [k for k in ['Sawtooth', 'Death Throes'] if k in uniq and hm['pts'] - priority - eps <= uniq[k]['pts'] < hm['pts']]
            if near:
                first = max(near, key=lambda k: uniq[k]['pts'])
                seq = list(uniq)
                seq.remove(first)
                seq.insert(seq.index('Heart Monitor'), first)
                uniq = {k: uniq[k] for k in seq}
        if 'Staircase' in uniq:
            uniq = {'Staircase': uniq['Staircase'], **uniq}
        return uniq
    if full and stair and ('Staircase' in uniq) and (out[0]['id'] in [1, 3, 5, 6]):
        otherwins = [m for m in uniq.values() if m['id'] not in [1, 3, 5, 6]]
        first = group(otherwins[0])
        uniq = {first: uniq[first], **uniq}
    return uniq

def original(i):
    return {group(q): q for q in data[i]['new'] if q['id']}

def head(i, d):
    return next(iter(d), fnames[fb(data[i]['scores'], False)])

def actual(i):
    return data[i]['new'][0]['name']

# Traits are independent of primary rank. The archived reviews omit Landmine.
def newtraits(i, remove=False, weak=False, skip=False, one=False, *, revised=True):
    s = data[i]
    e = eligible[i]
    x = s['scores']
    n = len(x)
    M = s['M']
    ts = {tnames[a] for a in passed(i) if a not in [1, 4, 9, 10, 12, 14, 15]}

    def yes(k, c):
        if c:
            ts.add(tnames[k] if type(k) == int else k)
    if remove:
        ts.discard(tnames[3])
    yes(1, any((t['grade'] in ['A-', 'A', 'A+', 'S-', 'S', 'S+', 'S++'] and t['s'] < M - 0.5 - eps for t in e['scenes'])))
    yes(4, x[0] - mean(x[1:]) > 1.5 + eps)
    arcs = [x[z['start']:z['start'] + z['length']] for z in e['validArcs']]
    yes(12, len(arcs) > 1 and 3 * sum((mean(u[:-1]) - u[-1] >= 0.75 - eps for u in arcs)) >= 2 * len(arcs))
    series = [r for r in bytitle[s['title']] if not skip or r['n'] >= 6]
    pos = next((j for j, r in enumerate(series) if r['id'] == e['id']))
    if pos > 0:
        drop = mean(series[pos - 1]['scores']) - M
        yes(9, drop > 0.1 + eps if weak else drop >= 1 - eps)
    nine = sum((y >= 9 for y in x))
    ten = x.count(10)
    absolute = nine * 2 > n or ten * 4 >= n
    yes('Absolute Peak', absolute)
    yes('Your Eggcellence', nine * 1000 > 333 * n and (not absolute))
    yes('10 or bust', nine > 0 and ten * 100 >= 49 * nine)
    hits = [j + 1 for j, v in enumerate(moves(x)) if x[j] >= M + 1 - eps and v <= -1.5 + eps and (x[j] != 10 or x[j + 1] <= mean(x[:j + 1]) - 0.5 + eps)]
    yes(10, len(hits) >= 2)
    yes('The Landmine', revised and s['landmine'] is not None)
    return ts

def before(i):
    return {tnames[a] for a in passed(i)}

def ids(fn):
    return [i for i in order if fn(i)]

def diff(fn):
    return [ids(lambda i: chk(i, fn(i))) for chk in [lambda i, t: set(original(i)) != set(t), lambda i, t: head(i, original(i)) != head(i, t), lambda i, t: actual(i) != head(i, t)]]


def runset(length="9%", neg=True, cut=True, edge=0.5, quiet=False, priority=5,
           zero=True, *, height=1.0, revised=True, experiment=BETA, candidates=None, uniformity=7.5, fade_mode='reweighted'):
    """Return primary results. See EXPERIMENTS for peak settings.

    Pass a dictionary as candidates to retain every qualifying region combination.
    Uniformity scales the within-peak SD curve. Set it to zero to isolate its effect.
    FADE_MODES compares the raw decline bands, reweighting and two consistency rules.
    """
    if fade_mode not in FADE_MODES:
        raise ValueError(f"Unknown Late Fade mode {fade_mode!r}. Choose from {FADE_MODES}.")
    return {i: trial(i, length=length, height=height, revised=revised, neg=neg,
                     cut=cut, edge=edge, quiet=quiet, priority=priority, zero=zero,
                     experiment=experiment, candidates=candidates, uniformity=uniformity,
                     fade_mode=fade_mode)
            for i in order}


def review3(length="12%", neg=True, cut=True, edge=0.5, quiet=True, priority=5, zero=True):
    """Review 3. Each switch can be isolated.

    neg replaces the older flat outside-high deduction. zero also removes
    positive exclusivity points. cut removes only the recovered-crash fee.
    edge is the minimum boundary step for Shooting Star. quiet discounts an
    inactive half. priority enables Staircase and the close-volatility tie rule.
    """
    return runset(length, neg, cut, edge, quiet, priority, zero, height=0.75, revised=False)


def base():
    return {i: trial(i) for i in order}

def wins(t, b):
    return [i for i in order if head(i, t[i]) != head(i, b[i])]

def changed(t, b):
    return [i for i in order if t[i].keys() != b[i].keys()]

def scores(t, b):
    return [i for i in order if t[i].keys() != b[i].keys() or any((abs(t[i][k]['pts'] - v['pts']) > 1e-07 for k, v in b[i].items()))]

def show(t, i):
    return ' / '.join((f"{k} {v['pts']:.2f} {v.get('reg', '')}" for k, v in t[i].items())) or head(i, t[i])

def listi(inds):
    return ', '.join((short(i) for i in inds)) or 'None'

def tag(t, i):
    z = t[i]
    return head(i, z) + (' ' + grade(next(iter(z.values()))) if z else '')

def pname(z, i):
    return next((k + ' ' + v['reg'] + ' · ' + grade(v) for k, v in z[i].items() if 'Peak' in k), 'None')


# 6. Verification. Calculate the numeric cells separately from the saved page.
# No HTML text is used as a classifier input. Ignore whitespace between words.
class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        elif tag == "tr":
            self.tables[-1].append([])
        elif tag in ("th", "td"):
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("th", "td"):
            self.tables[-1][-1].append(" ".join("".join(self.cell).split()))
            self.cell = None


def report_tables(b, scenarios, quiet_only, restored_only):
    """Rebuild the 11 data tables of Review 3, including its two manual examples."""
    named = {short(i): i for i in order}
    t = scenarios["12%"]
    horizon = named["Log Horizon S2"]
    wistoria = named["Wistoria: Wand and Sword S1"]
    nabari = named["Nabari no Ou S1"]
    tables = []
    samples = []
    for score in (6.99, 7, 7.25, 7.50, 7.75, 8):
        samples.append([f"{score:.2f}" + (" or higher" if score == 8 else ""),
                        "0 or less" if score == 8 else f"{8 - score:.2f}",
                        fmt(-outside_penalty(8, score))])
    tables.append(samples)
    haruhi = []
    for season in ("S1", "S2"):
        i = named["Haruhi Suzumiya " + season]
        key = "Singular Peak"
        q = t[i][key]
        haruhi.append(["Haruhi " + season, grade(original(i)[key]), grade(b[i][key]),
                       f"{q['raw'] - q['exclusion']:.2f}", fmt(-q["deduction"]), grade(q)])
    tables.append(haruhi)
    tables.append([[name, tag(z, horizon), tag(z, wistoria),
                    sum(any("Peak" in v for v in z[i]) for i in order),
                    listi(wins(z, t)) if name != "12%" else "Baseline"]
                   for name, z in scenarios.items()])
    for name, z in scenarios.items():
        if name != "12%":
            tables.append([[short(i), pname(t, i), pname(z, i)] for i in changed(z, t)])
    tables.append([[label, *(grade(z[nabari][k]) for k in
                    ("The Collapse", "Heart Monitor", "Shooting Star")), head(nabari, z[nabari])]
                   for label, z in [("Review 2", b), ("Only quiet halves", quiet_only),
                   ("Only restore Collapse", restored_only), ("All changes", t)]])
    tables.append([[short(i), tag(b, i), tag(t, i)] for i in wins(t, b)])
    tables.append([[short(i), q["reg"], F(q["weak"]), F(q["top"]), F(q["deduction"]),
                    str(10 if 2*q["qty"] > data[i]["n"] else 0), grade(q)]
                   for i in order for q in t[i].values() if "weak" in q])
    tables.append([[short(i), show(b, i), show(t, i)] for i in order])
    return [[[" ".join(str(v).split()) for v in row] for row in table] for table in tables]


def compare_report(path, expected):
    saved = Tables()
    saved.feed(path.read_text(encoding="utf-8"))
    saved.close()
    differences, details = [], []
    if len(saved.tables) != len(expected):
        differences.append(f"Expected {len(expected)} tables and found {len(saved.tables)}.")
    for number, calc_rows in enumerate(expected):
        table = saved.tables[number] if number < len(saved.tables) else []
        actual = table[1:]
        start = len(differences)
        for row in range(max(len(actual), len(calc_rows))):
            left = actual[row] if row < len(actual) else []
            right = calc_rows[row] if row < len(calc_rows) else []
            for col in range(max(len(left), len(right))):
                a = left[col] if col < len(left) else None
                b = right[col] if col < len(right) else None
                if a != b:
                    differences.append(dict(table=number+1, row=row+1, column=col+1, html=a, computed=b))
        details.append(dict(table=number+1, heading=table[0] if table else [],
                            rows=len(calc_rows), cells=sum(map(len, calc_rows)),
                            differences=len(differences)-start))
    return dict(file=path.name, tables=details, differences=differences)


def sensitivity():
    """One legal ±0.25 edit per score. Recompute the shape and the promoted trait."""
    out = {}
    for i in order:
        s, prior = data[i], results[i]
        current = head(i, trial(i))
        counts, kept = Counter(), Counter()
        try:
            for j, value in enumerate(s["scores"]):
                for change in (0.25, -0.25):
                    if not 0 <= value + change <= 10:
                        continue
                    x = list(s["scores"])
                    x[j] += change
                    data[i] = dict(s, **calc(x), scores=x)
                    results[i] = dict(prior)
                    results[i][15] = ("Yes" if death(x, s["k"])[0] else "No", "")
                    proposed = trial(i)
                    counts[head(i, proposed)] += 1
                    kept.update(list(proposed))
        finally:
            data[i], results[i] = s, prior
        total = sum(counts.values())
        out[s["id"]] = dict(wins=counts, kept=kept, flips=total-counts[current], total=total)
    return out


# 7. Command line and export. CSV is for reading, JSON preserves unrounded scores.
def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8")


def write_peak_trials(path, current):
    """Hold all non-peak rules fixed and show even changes below first place."""
    trials = {"9% +1.00": current, "9% +0.75": runset(height=0.75),
              "9% +1.25": runset(height=1.25), "9% ceil +1.00": runset("9% ceil"),
              "1 ep +1.00": runset("1 ep"), "1 ep +0.75": runset("1 ep", height=0.75),
              "12% +0.75": runset("12%", height=0.75)}
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Installment", "Setting", "Winner", "Peak match"])
        for i in order:
            for label, table in trials.items():
                writer.writerow([data[i]["id"], label, tag(table, i), pname(table, i)])


def selected_peak(matches):
    return next((q for q in matches.values() if 'peaks' in q), None)


def write_peak_map(path, trials, options):
    """Draw titles once, then show comparable alternatives across all runs."""
    qualifying = [i for i in order if options[BETA][i]]
    pool = sorted({data[i]['title'] for i in qualifying} - {'Naruto'})
    sample = random.Random(20270102).sample(pool, min(10, len(pool)))
    shown = [i for title in ['Naruto', *sample] for i in qualifying if data[i]['title'] == title]
    lines = ['# Peak comparisons', '',
             f'Drew {len(sample)} random series from titles with an eligible peak using seed 20270102. '
             'Naruto is shown separately when eligible. Episode numbers restart each season.', '',
             'A column represents one candidate. It appears if it comes within five points of the best peak '
             'in any run. **Bold** marks the selected peak even if a different archetype wins overall. '
             'Ties use unrounded scores and the [selection rules](../SCORING.md#candidate-selection). '
             'The [full list](peak_candidates.csv) includes every other option.', '',
             'The [scoring guide](../SCORING.md#peak-experiments) explains each setting. '
             'C1-old through C3-old keep the previous cost at +1. D4g adds the two-episode guard. '
             'E0 through E4 remove Coverage. All other rules stay fixed across columns and runs.', '',
             '| Installment | Beta Version | Other selections and the runs that chose them |',
             '|---|---|---|']
    for i in shown:
        regions = defaultdict(list)
        for e, table in trials.items():
            regions[selected_peak(table[i])['reg']].append(e)
        standard = selected_peak(trials[BETA][i])['reg']
        changes = [f"{r} ({', '.join(runs)})" for r, runs in regions.items() if r != standard]
        name = short(i).replace('|', '&#124;')
        lines.append(f"| {name} | {standard} | {'<br>'.join(changes) or 'Unchanged'} |")
    lines.append('')
    for i in shown:
        candidates = sorted({q['reg'] for e, items in options.items() for q in items[i]
                             if q['pts'] >= selected_peak(trials[e][i])['pts'] - 5 - eps})
        labels = [f'P{j+1}' for j in range(len(candidates))]
        lines += ['## ' + short(i), '',
                  f'Showing {len(candidates)} of {len(options[BETA][i])} options assessed in each run.', '']
        lines.extend(f'- **{label}** {region}' for label, region in zip(labels, candidates))
        lines += ['', '| Run | ' + ' | '.join(labels) + ' | Overall winner |',
                  '|---|' + '---:|' * len(labels) + '---|']
        for e, table in trials.items():
            best = selected_peak(table[i])
            scores = {q['reg']: grade(q) for q in options[e][i]}
            cells = [f'**{scores[r]}**' if r == best['reg'] else scores[r] for r in candidates]
            lines.append('| ' + ' | '.join([e, *cells, tag(table, i)]) + ' |')
        lines.append('')
    path.write_text('\n'.join(lines), encoding='utf-8')


def write_fade_trials(path, current):
    trials = {m: current if m == 'reweighted' else runset(fade_mode=m) for m in FADE_MODES}
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Installment", "Mode", "After", "Gap", "Band", "Base", "Decline pts",
                         "Support pts", "Consistency pts", "Fit pts", "Late Fade", "Overall winner",
                         "Whole SD", "Earlier SD", "Later SD", "Explained fraction", "Trend correlation",
                         "Long Goodbye"])
        for i in order:
            s = data[i]
            for mode, table in trials.items():
                q = table[i].get('Late Fade')
                if not q:
                    continue
                b = q['b']
                split = s['splits'][b-2]
                parts = ['gap_points', 'support_points', 'stability_points', 'fit_points']
                writer.writerow([short(i), mode, ep(b), F(split['g']), F(q['band']), 45,
                                 *[F(q[k]) for k in parts], grade(q), tag(table, i),
                                 F(s['S']), F(sd(s['scores'][:b])), F(sd(s['scores'][b:])),
                                 F(split['fit']), F(s['r']),
                                 grade(table[i]['Long Goodbye']) if 'Long Goodbye' in table[i] else ''])


def write_peak_comparison(folder, current):
    """Rerank identical sets of windows and trace the winning rivals."""
    trials, options = {}, {}
    for e in EXPERIMENTS:
        options[e] = {}
        trials[e] = runset(experiment=e, candidates=options[e])
    assert trials[BETA] == current
    write_peak_map(folder / 'peak_map.md', trials, options)
    with (folder / "peak_exclusivity.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Installment", "Run", "Candidate count", "Selected peak", "Episodes",
                         "Between", "Within", "Similarity", "Coverage pts", "Complete edges pts",
                         "Edge contrast pts", "Subtotal", "Coverage fee",
                         "Rival and border cost", "Peak strength", "Overall winner"])
        for i in order:
            for e, table in trials.items():
                q = selected_peak(table[i])
                row = [short(i), e, len(options[e][i])]
                if q:
                    row.extend([group(q), q['reg'], F(q['between_similarity']), F(q['within_similarity']),
                                F(q['parts']['similarity']),
                                *[F(q['parts'].get(k, 0)) for k in ('coverage', 'complete_edges', 'edge_contrast')],
                                F(q['raw']), q['coverage_fee'],
                                F(q['deduction']), grade(q)])
                else:
                    row.extend([''] * 12)
                writer.writerow(row + [tag(table, i)])
    with (folder / "peak_variance.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        fields = ['low', 'rival', 'score', 'distance', 'fee', 'retained', 'extension_sd_change',
                  'before_relief', 'window', 'window_count', 'window_mean', 'window_gap', 'relief',
                  'factor', 'border', 'border_sd_change', 'continuity', 'cost']
        writer = csv.writer(stream)
        writer.writerow(["Installment", "Run", "Match", "Episodes", "Ratings", "Population variance",
                         "SD", "Mean movement", "Within before averaging", *fields])
        for i in order:
            x = data[i]['scores']
            for e, table in trials.items():
                q = selected_peak(table[i])
                if not q:
                    continue
                for p, detail in zip(q['peaks'], q['rivals']):
                    values = x[p[0]:p[1]]
                    writer.writerow([short(i), e, group(q), peaklabel(p), ' '.join(map(str, values)),
                                     F(pvariance(values)), F(sd(values)),
                                     F(movement(values)) if len(values) > 1 else '',
                                     F(peak_uniformity(values)),
                                     *[F(v) if isinstance(v, float) else v for v in
                                       (detail.get(field, '') for field in fields)]])
    with (folder / "peak_candidates.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Installment", "Pattern", "Episodes", "Between", "Within", "Beta subtotal",
                         "Beta coverage fee", *EXPERIMENTS, "Selected in"])
        for i in order:
            for j, q in sorted(enumerate(options[BETA][i]), key=lambda item: -item[1]['pts']):
                row = [short(i), group(q), q['reg'], F(q['between_similarity']),
                       F(q['within_similarity']), F(q['raw']), q['coverage_fee']]
                selected = []
                for e, items in options.items():
                    other = items[i][j]
                    assert other['reg'] == q['reg']
                    row.append(grade(other))
                    if other is selected_peak(trials[e][i]):
                        selected.append(e)
                writer.writerow(row + [', '.join(selected)])


def write_splits(path, current):
    """Export all relevant splits, including both final rejection checks."""
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Installment", "Pattern", "After", "Outcome", "Earlier mean", "Later mean",
                         "Opening", "Middle", "Ending", "Gap", "Immediate drop", "Median drop",
                         "Earlier movement", "Fade support left", "Fade support right", "Base",
                         "Gap pts", "Immediate pts", "Median pts", "Combined crash pts",
                         "Support pts", "Abruptness relative to normal movement", "Consistency pts", "Fit pts", "End similarity fee",
                         "Score", "Raw decline band", "Collapse cutoff", "Ending points in order"])
        for i in order:
            s = data[i]
            candidates = list(collapse_candidates(s))
            if 'Late Fade' in current[i]:
                candidates.extend(late_fade(q, s['O'], s['C']) for q in s['splits'] if fade_split(q, s['n'], .75))
            for z in candidates:
                b = z['b']
                q = s['splits'][b-2]
                name = names[z['id']]
                status = "selected" if b == current[i].get(name, {}).get('b') else "alternate"
                if z['id'] == 8:
                    previous, rebound, _ = cuts(s, z)
                    rejected = [k for k, flag in [('earlier pair', previous), ('rebound', rebound)] if flag]
                    if rejected:
                        status = 'rejected - ' + ', '.join(rejected)
                    checks = ['', '', 50]
                    extra = ['', F(z['cutoff']), ' | '.join(map(F, z['support']))]
                else:
                    checks = [f"{q['left']} of {b}", f"{q['right']} of {s['n'] - b}", 45]
                    extra = [F(z['band']), '', '']
                points = ['gap_points', 'immediate', 'median_drop', 'crash_points', 'support_points',
                          'abruptness_relative_to_normal_movement', 'stability_points', 'fit_points', 'penalty']
                writer.writerow([short(i), name, ep(b), status, F(q['u']), F(q['v']),
                                 *[F(s[k]) for k in ('O', 'C', 'E')],
                                 *[F(q[k]) for k in ('g', 'j', 'd', 'A0')], *checks,
                                 *[F(z[k]) if k in z else '' for k in points],
                                 '' if status.startswith('rejected') else grade(z), *extra])


def write_landmines(path):
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        fields = ['floor', 'min_gap', 'season_gap', 'mean_gap', 'weighted_gap', 'depth_points',
                  'sd_before', 'sd_after', 'removed_share', 'relative_drop', 'drop_per_share',
                  'quiet_factor', 'volatility_points', 'connected', 'connected_penalty', 'pts']
        writer.writerow(["Installment", "Episodes", "Scores", "Season mean", "Base", *fields])
        for i in order:
            q = data[i]["landmine"]
            if q:
                writer.writerow([short(i), q['reg'], ', '.join(map(str, q['scores'])),
                                 data[i]['M'], 45, *[q[k] for k in fields]])


def main():
    parser = argparse.ArgumentParser(description="Recalculate anime fingerprints offline.")
    parser.add_argument("--anime", type=Path, help="Parse Anime.txt instead of the embedded inputs.")
    parser.add_argument("--verify", type=Path, help="Compare all Review 3 HTML table bodies.")
    parser.add_argument("--out", type=Path, default=Path("fingerprint-results"),
                        help="Destination directory. Existing result files are replaced.")
    parser.add_argument("--sensitivity", action="store_true", help="Repeat Review 2 quarter-point edits.")
    parser.add_argument("--landmine-share", type=float, default=.20,
                        help="Maximum fraction of landmine episodes, default 0.20.")
    args = parser.parse_args()
    if not 0 <= args.landmine_share <= 1:
        parser.error("--landmine-share must be between 0 and 1")
    records = parse_database(args.anime) if args.anime else SNAPSHOT
    initialize(records, landmine_share=args.landmine_share)
    args.out.mkdir(parents=True, exist_ok=True)
    b = base()
    current = runset()
    write_peak_trials(args.out / "peak_trials.csv", current)
    write_peak_comparison(args.out, current)
    write_landmines(args.out / "landmines.csv")
    write_splits(args.out / "declines.csv", current)
    write_fade_trials(args.out / "fade_trials.csv", current)
    scenarios = {name: review3(name) for name in LENGTHS}
    t = scenarios["12%"]
    quiet_only = review3(neg=False, cut=False, edge=0, priority=0)
    restored_only = review3(neg=False, quiet=False, edge=0, priority=0)
    summary = dict(installments=len(records), eligible=len(order), landmine_share=args.landmine_share,
                   eligible_scores=sum(s["n"] for s in data), all_scores=sum(s["n"] for s in records),
                   parsed_inputs_equal_snapshot=(records == SNAPSHOT),
                   current_matches=sum(map(len, current.values())),
                   changes_since_review3=[dict(show=short(i), previous=tag(t, i), current=tag(current, i))
                                          for i in wins(current, t)],
                   review2_matches=sum(map(len, b.values())), review3_matches=sum(map(len, t.values())),
                   traits=sum(len(newtraits(i)) for i in order),
                   winners_changed_between_reviews=[short(i) for i in wins(t, b)],
                   match_sets_changed_between_reviews=[short(i) for i in changed(t, b)],
                   scores_or_matches_changed_between_reviews=len(scores(t, b)))
    if args.anime:
        raw = args.anime.read_bytes()
        blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        summary.update(anime_blob=blob, source_bytes_match=(blob == SOURCE_BLOB))
    full = {}
    with (args.out / "matches.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Installment", "Scores", "Mean", "Current winner", "Current matches",
                         "Review 2 winner", "Review 3 winner",
                         "Review 2 matches", "Review 3 matches", "Secondary traits",
                         *[f"Review 3 winner at {k}" for k in list(LENGTHS)[1:]]])
        for i in order:
            s = data[i]
            traits = sorted(newtraits(i))
            writer.writerow([s["id"], s["n"], F(s["M"]), tag(current, i), show(current, i),
                             tag(b, i), tag(t, i), show(b, i),
                             show(t, i), " | ".join(traits), *[tag(scenarios[k], i) for k in list(LENGTHS)[1:]]])
            full[s["id"]] = dict(input=eligible[i], statistics={k:s[k] for k in ("M","S","A","r","O","C","E","k")},
                                 draft=s["new"], draft_trait_checks=results[i], structure=trial(i,False),
                                 review2=b[i], review3=t[i], current=current[i],
                                 winner=head(i, current[i]), traits=traits, landmine=s["landmine"],
                                 lengths={k:z[i] for k,z in scenarios.items()},
                                 quiet_only=quiet_only[i], restored_only=restored_only[i])
        for s in records:
            if s["n"] >= 6:
                continue
            label = fnames[fb(s["scores"], False)]
            full[s["id"]] = dict(input=s, winner=label, traits=[])
            writer.writerow([s["id"],s["n"],F(mean(s["scores"])) if s["n"] else "",
                             label,"",label,label,"","","",*[label]*(len(LENGTHS)-1)])
    write_json(args.out / "full_results.json", full)
    if args.sensitivity:
        tests = sensitivity()
        write_json(args.out / "sensitivity.json", tests)
        summary.update(single_score_edits=sum(r["total"] for r in tests.values()),
                       review2_winner_flips=sum(r["flips"] for r in tests.values()))
    if args.verify:
        try:
            tables = report_tables(b, scenarios, quiet_only, restored_only)
            check = compare_report(args.verify, tables)
            write_json(args.out / "recalculated_tables.json", tables)
        except KeyError as exc:
            check = dict(tables=[], differences=[f"Missing reference case or pattern {exc}"])
        write_json(args.out / "comparison.json", check)
        summary.update(tables_checked=len(check["tables"]), rows_checked=sum(x["rows"] for x in check["tables"]),
                       cells_checked=sum(x["cells"] for x in check["tables"]),
                       html_differences=len(check["differences"]))
    write_json(args.out / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if summary.get("html_differences", 0) else 0


# 8. Parsed inputs only. Override with --anime to read the source directly.
SNAPSHOT = [{'id': 'The Misfit of Demonking Academy S1',
  'name': 'The Misfit of Demonking Academy [DROPPED]',
  'title': 'The Misfit of Demonking Academy',
  'season': 'Season 1',
  'dropped': True,
  'unfinished': True,
  'n': 4,
  'scores': [2, 2, 2, 2],
  'official': 2,
  'scenes': [],
  'validArcs': []},
 {'id': 'Erased S1',
  'name': 'Erased',
  'title': 'Erased',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [6.23, 6.23, 9, 6.23, 6.23, 9, 6.23, 6.23, 6.23, 9, 6.23, 6.23],
  'official': 6.7,
  'scenes': [{'idx': 10, 's': 6.23, 'grade': 'A+'}, {'idx': 11, 's': 6.23, 'grade': 'B+'}],
  'validArcs': []},
 {'id': 'Vinland Saga S1',
  'name': 'Vinland Saga',
  'title': 'Vinland Saga',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 24,
  'scores': [7.82,
             9,
             9,
             10,
             7.82,
             10,
             10,
             9,
             7.82,
             9,
             9,
             9,
             7.82,
             7.82,
             7.82,
             7.82,
             9,
             10,
             10,
             10,
             10,
             7.82,
             9,
             10],
  'official': 10,
  'scenes': [],
  'validArcs': []},
 {'id': 'Vinland Saga S2',
  'name': 'Vinland Saga',
  'title': 'Vinland Saga',
  'season': 'Season 2',
  'dropped': False,
  'unfinished': False,
  'n': 24,
  'scores': [3.5,
             2.75,
             5.25,
             7,
             6.5,
             7,
             3.75,
             8.25,
             9,
             9,
             5.25,
             9,
             3,
             2,
             7.5,
             7.5,
             5,
             8,
             6.25,
             5,
             8.5,
             10,
             9.5,
             5],
  'official': 6.4,
  'scenes': [{'idx': 21, 's': 10, 'grade': 'S+'}, {'idx': 22, 's': 9.5, 'grade': 'B'}],
  'validArcs': []},
 {'id': 'Naruto S1',
  'name': 'Naruto',
  'title': 'Naruto',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 35,
  'scores': [6,
             3.5,
             6.25,
             7.5,
             6.5,
             8.5,
             6.5,
             9,
             7.25,
             6,
             4.25,
             9,
             8,
             7.75,
             9,
             10,
             10,
             10,
             10,
             3,
             6,
             7.25,
             8,
             8,
             8,
             6.5,
             9.25,
             9,
             10,
             6.25,
             4,
             7.75,
             6.25,
             6.5,
             6.5],
  'official': 8.05,
  'scenes': [{'idx': 13, 's': 7.75, 'grade': 'B'},
             {'idx': 15, 's': 10, 'grade': 'S+'},
             {'idx': 16, 's': 10, 'grade': 'A+'},
             {'idx': 17, 's': 10, 'grade': 'A+'},
             {'idx': 18, 's': 10, 'grade': 'S+'},
             {'idx': 29, 's': 6.25, 'grade': 'S+'}],
  'validArcs': [{'start': 0, 'length': 5}, {'start': 5, 'length': 14}]},
 {'id': 'Naruto S2',
  'name': 'Naruto',
  'title': 'Naruto',
  'season': 'Season 2',
  'dropped': False,
  'unfinished': False,
  'n': 48,
  'scores': [5.75,
             8.75,
             6.5,
             6.5,
             6.25,
             3.25,
             2.5,
             6.5,
             4,
             8.25,
             10,
             7,
             10,
             10,
             10,
             7.25,
             4,
             8,
             7.75,
             6,
             8,
             9,
             6.5,
             5.75,
             7.25,
             10,
             7.75,
             7.75,
             8,
             5.5,
             6,
             8,
             9.5,
             9.5,
             6.75,
             10,
             6.75,
             8,
             8,
             8,
             9.25,
             9.25,
             10,
             5,
             9.5,
             9,
             10,
             7.75],
  'official': 8.08,
  'scenes': [{'idx': 12, 's': 10, 'grade': 'S'},
             {'idx': 13, 's': 10, 'grade': 'A'},
             {'idx': 14, 's': 10, 'grade': 'S+'},
             {'idx': 22, 's': 6.5, 'grade': 'A+'},
             {'idx': 25, 's': 10, 'grade': 'A'},
             {'idx': 32, 's': 9.5, 'grade': 'B+'},
             {'idx': 35, 's': 10, 'grade': 'A'},
             {'idx': 40, 's': 9.25, 'grade': 'B+'}],
  'validArcs': []},
 {'id': 'Naruto S3',
  'name': 'Naruto',
  'title': 'Naruto',
  'season': 'Season 3',
  'dropped': False,
  'unfinished': False,
  'n': 46,
  'scores': [10,
             8.25,
             7.75,
             7.5,
             8.5,
             8.5,
             8,
             8,
             9,
             7.75,
             8.25,
             9,
             4.25,
             8,
             7.75,
             5,
             8,
             7,
             9,
             7.25,
             8.25,
             6.75,
             6,
             4.5,
             5.75,
             9,
             10,
             8.25,
             8.5,
             8,
             6.5,
             6,
             7.25,
             8,
             8,
             6.75,
             9.5,
             7.5,
             8.5,
             10,
             8.75,
             7.5,
             9,
             10,
             8.25,
             8.25],
  'official': 8.36,
  'scenes': [{'idx': 10, 's': 8.25, 'grade': 'A'},
             {'idx': 34, 's': 8, 'grade': 'A'},
             {'idx': 36, 's': 9.5, 'grade': 'B+'},
             {'idx': 37, 's': 7.5, 'grade': 'B'},
             {'idx': 40, 's': 8.75, 'grade': 'C+'},
             {'idx': 43, 's': 10, 'grade': 'S+'}],
  'validArcs': []},
 {'id': 'Cyberpunk: Edgerunners S1',
  'name': 'Cyberpunk: Edgerunners',
  'title': 'Cyberpunk: Edgerunners',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 10,
  'scores': [7.25, 8, 8, 9, 8.75, 10, 8.25, 8.5, 9.5, 9],
  'official': 8.6,
  'scenes': [],
  'validArcs': []},
 {'id': 'In/Spectre S1',
  'name': 'In/Spectre',
  'title': 'In/Spectre',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [8.25, 8, 7, 5.5, 6.75, 7.5, 7.75, 6.75, 4.25, 4.25, 3, 6.75],
  'official': 6.81,
  'scenes': [],
  'validArcs': []},
 {'id': 'In/Spectre S2',
  'name': 'In/Spectre',
  'title': 'In/Spectre',
  'season': 'Season 2',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [4, 4.25, 6, 6.25, 7, 6.25, 6, 7, 8.25, 7.75, 8.5, 7.75],
  'official': 7.58,
  'scenes': [],
  'validArcs': []},
 {'id': 'Mato Seihei no Slave S1',
  'name': 'Mato Seihei no Slave',
  'title': 'Mato Seihei no Slave',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [8, 6.25, 7, 7.75, 6.5, 5.5, 6.25, 6.5, 7.75, 7.25, 7.75, 5.75],
  'official': 7.35,
  'scenes': [],
  'validArcs': []},
 {'id': 'Meiji Gekken: 1874 S1',
  'name': 'Meiji Gekken: 1874',
  'title': 'Meiji Gekken: 1874',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 10,
  'scores': [5.5, 5.5, 7.25, 5.75, 5.25, 6, 9, 6.5, 7.5, 7.5],
  'official': 7.08,
  'scenes': [],
  'validArcs': []},
 {'id': 'Next Senki Ehrgeiz S1',
  'name': 'Next Senki Ehrgeiz',
  'title': 'Next Senki Ehrgeiz',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [6.75, 7.25, 7.75, 6, 6.75, 7.75, 7.75, 7.5, 8.25, 8.5, 8, 6.25],
  'official': 7.88,
  'scenes': [],
  'validArcs': []},
 {'id': 'Lucifer and the Biscuit Hammer S1',
  'name': 'Lucifer and the Biscuit Hammer [DROPPED]',
  'title': 'Lucifer and the Biscuit Hammer',
  'season': 'Season 1',
  'dropped': True,
  'unfinished': True,
  'n': 3,
  'scores': [7.5, 5, 5],
  'official': 5,
  'scenes': [],
  'validArcs': []},
 {'id': 'RErideD: Derrida, Who Leaps Through Time S1',
  'name': 'RErideD: Derrida, Who Leaps Through Time [DROPPED]',
  'title': 'RErideD: Derrida, Who Leaps Through Time',
  'season': 'Season 1',
  'dropped': True,
  'unfinished': True,
  'n': 5,
  'scores': [6.5, 7, 5.5, 7.5, 6],
  'official': 5.5,
  'scenes': [],
  'validArcs': []},
 {'id': 'Ishida and Asakura S1',
  'name': 'Ishida and Asakura',
  'title': 'Ishida and Asakura',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 1,
  'scores': [7],
  'official': 7,
  'scenes': [],
  'validArcs': []},
 {'id': 'Metallic Rouge S1',
  'name': 'Metallic Rouge',
  'title': 'Metallic Rouge',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 13,
  'scores': [8.5, 9.5, 7.75, 9, 8.5, 6.5, 7.5, 8, 7, 8.25, 8.5, 9.25, 7.5],
  'official': 8.25,
  'scenes': [],
  'validArcs': []},
 {'id': 'Takt op.Destiny S1',
  'name': 'Takt op.Destiny',
  'title': 'Takt op.Destiny',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [7.5, 9.25, 6.5, 4, 5, 6.5, 6.75, 6.75, 7.25, 8, 4.75, 10],
  'official': 7.35,
  'scenes': [],
  'validArcs': []},
 {'id': 'The Vampire Dies In No Time S1',
  'name': 'The Vampire Dies In No Time',
  'title': 'The Vampire Dies In No Time',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [7.5, 6.5, 5.25, 6.5, 6.25, 7.75, 7.25, 6.25, 6.25, 5.5, 6.75, 6.25],
  'official': 7,
  'scenes': [],
  'validArcs': []},
 {'id': 'Angel Beats! S1',
  'name': 'Angel Beats!',
  'title': 'Angel Beats!',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 13,
  'scores': [8.75, 9.5, 9.5, 7.5, 9.5, 8.5, 9.5, 9, 10, 6.5, 7, 8.25, 6.75],
  'official': 8.28,
  'scenes': [],
  'validArcs': []},
 {'id': "Heaven's Design Team S1",
  'name': "Heaven's Design Team",
  'title': "Heaven's Design Team",
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [6.25, 7.5, 7.75, 6.5, 6.25, 5.25, 8, 5.75, 6.75, 6, 6.75, 7.25],
  'official': 7.25,
  'scenes': [],
  'validArcs': []},
 {'id': 'Sakamoto Desu Ga? S1',
  'name': 'Sakamoto Desu Ga?',
  'title': 'Sakamoto Desu Ga?',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [8, 7, 6.75, 8.5, 8.5, 7.75, 7, 5.5, 3.5, 6.25, 4.75, 5],
  'official': 5.5,
  'scenes': [{'idx': 0, 's': 8, 'grade': 'C'}],
  'validArcs': []},
 {'id': 'The Wrong Way to Use Healing Magic S1',
  'name': 'The Wrong Way to Use Healing Magic',
  'title': 'The Wrong Way to Use Healing Magic',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 13,
  'scores': [9, 8.5, 6.5, 5, 4.75, 5.25, 8, 8, 8.75, 6.25, 4.5, 4.5, 6],
  'official': 6.04,
  'scenes': [{'idx': 0, 's': 9, 'grade': 'B-'},
             {'idx': 8, 's': 8.75, 'grade': 'A+'},
             {'idx': 9, 's': 6.25, 'grade': 'B'}],
  'validArcs': [{'start': 1, 'length': 6},
                {'start': 7, 'length': 2},
                {'start': 9, 'length': 2},
                {'start': 11, 'length': 2}]},
 {'id': 'BlueLock S1',
  'name': 'BlueLock',
  'title': 'BlueLock',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 24,
  'scores': [9.5,
             7.5,
             7.5,
             8.75,
             9.75,
             8.5,
             6.5,
             8.5,
             6.5,
             7.5,
             6,
             9,
             9,
             8.25,
             9.25,
             8.25,
             10,
             7,
             8.25,
             6.25,
             6.5,
             8,
             7,
             6.25],
  'official': 8.2,
  'scenes': [{'idx': 0, 's': 9.5, 'grade': 'B'},
             {'idx': 4, 's': 9.75, 'grade': 'S+'},
             {'idx': 6, 's': 6.5, 'grade': 'B+'},
             {'idx': 14, 's': 9.25, 'grade': 'A'},
             {'idx': 16, 's': 10, 'grade': 'S'},
             {'idx': 17, 's': 7, 'grade': 'B'},
             {'idx': 18, 's': 8.25, 'grade': 'B'},
             {'idx': 22, 's': 7, 'grade': 'B'},
             {'idx': 23, 's': 6.25, 'grade': 'A'}],
  'validArcs': [{'start': 0, 'length': 11}, {'start': 11, 'length': 13}]},
 {'id': 'BlueLock S2',
  'name': 'BlueLock',
  'title': 'BlueLock',
  'season': 'Season 2',
  'dropped': False,
  'unfinished': False,
  'n': 14,
  'scores': [7.25, 6.75, 7.75, 5, 3.5, 3.5, 10, 9.75, 9, 9.25, 8.75, 9.25, 8.5, 9.25],
  'official': 7.7,
  'scenes': [{'idx': 9, 's': 9.25, 'grade': 'A'},
             {'idx': 10, 's': 8.75, 'grade': 'A'},
             {'idx': 13, 's': 9.25, 'grade': 'S'}],
  'validArcs': [{'start': 0, 'length': 5}, {'start': 5, 'length': 9}]},
 {'id': 'Goblin Slayer S1',
  'name': 'Goblin Slayer',
  'title': 'Goblin Slayer',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [10, 10, 10, 7.5, 6.25, 9, 9, 8.5, 7.25, 8.75, 10, 9.25],
  'official': 9.3,
  'scenes': [{'idx': 0, 's': 10, 'grade': 'B'},
             {'idx': 1, 's': 10, 'grade': 'S+'},
             {'idx': 5, 's': 9, 'grade': 'B'},
             {'idx': 6, 's': 9, 'grade': 'B+'},
             {'idx': 9, 's': 8.75, 'grade': 'B-'},
             {'idx': 10, 's': 10, 'grade': 'A'}],
  'validArcs': [{'start': 0, 'length': 12}]},
 {'id': 'Goblin Slayer Movie 1',
  'name': 'Goblin Slayer',
  'title': 'Goblin Slayer',
  'season': 'Movie 1',
  'dropped': False,
  'unfinished': False,
  'n': 3,
  'scores': [7, 8, 7.5],
  'official': 5.5,
  'scenes': [],
  'validArcs': [{'start': 0, 'length': 3}]},
 {'id': 'Goblin Slayer S2',
  'name': 'Goblin Slayer',
  'title': 'Goblin Slayer',
  'season': 'Season 2',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [9.75, 9.25, 8, 5.5, 5.5, 8.5, 7.5, 4.5, 7.5, 5.25, 7, 5.5],
  'official': 7,
  'scenes': [{'idx': 1, 's': 9.25, 'grade': 'B'},
             {'idx': 6, 's': 7.5, 'grade': 'C+'},
             {'idx': 8, 's': 7.5, 'grade': 'C'}],
  'validArcs': [{'start': 0, 'length': 12}]},
 {'id': 'Dandadan S1',
  'name': 'Dandadan',
  'title': 'Dandadan',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [8, 7, 7, 8.5, 5.75, 7.25, 10, 8, 10, 4.25, 6.5, 5.25],
  'official': 7.79,
  'scenes': [{'idx': 0, 's': 8, 'grade': 'C-'},
             {'idx': 3, 's': 8.5, 'grade': 'B+'},
             {'idx': 6, 's': 10, 'grade': 'B+'},
             {'idx': 7, 's': 8, 'grade': 'A'}],
  'validArcs': [{'start': 0, 'length': 4},
                {'start': 4, 'length': 3},
                {'start': 7, 'length': 2},
                {'start': 10, 'length': 2}]},
 {'id': 'Isekai Shikkaku S1',
  'name': 'Isekai Shikkaku [DROPPED]',
  'title': 'Isekai Shikkaku',
  'season': 'Season 1',
  'dropped': True,
  'unfinished': True,
  'n': 2,
  'scores': [5.75, 5.25],
  'official': 3.5,
  'scenes': [],
  'validArcs': []},
 {'id': 'I May Be A Guild Receptionist... S1',
  'name': 'I May Be A Guild Receptionist... [DROPPED]',
  'title': 'I May Be A Guild Receptionist...',
  'season': 'Season 1',
  'dropped': True,
  'unfinished': True,
  'n': 4,
  'scores': [7.75, 8, 4, 3.25],
  'official': 4.75,
  'scenes': [{'idx': 0, 's': 7.75, 'grade': 'A-'}, {'idx': 1, 's': 8, 'grade': 'B'}],
  'validArcs': []},
 {'id': 'Spice and Wolf S1',
  'name': 'Spice and Wolf',
  'title': 'Spice and Wolf',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 13,
  'scores': [8.25, 9.25, 8.75, 8.25, 6.75, 8, 7.75, 7.75, 7.25, 8, 7, 8.5, 10],
  'official': 8.6,
  'scenes': [{'idx': 5, 's': 8, 'grade': 'A'},
             {'idx': 6, 's': 7.75, 'grade': 'B-'},
             {'idx': 12, 's': 10, 'grade': 'A+'}],
  'validArcs': [{'start': 0, 'length': 6}, {'start': 6, 'length': 7}]},
 {'id': 'Spice and Wolf OVA 1',
  'name': 'Spice and Wolf',
  'title': 'Spice and Wolf',
  'season': 'OVA 1',
  'dropped': False,
  'unfinished': False,
  'n': 1,
  'scores': [9],
  'official': 9,
  'scenes': [{'idx': 0, 's': 9, 'grade': 'B'}],
  'validArcs': []},
 {'id': 'Spice and Wolf S2',
  'name': 'Spice and Wolf',
  'title': 'Spice and Wolf',
  'season': 'Season 2',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [6.5, 6.5, 7.75, 8.25, 8.5, 8.25, 7.25, 6, 6, 7, 8, 8],
  'official': 7.3,
  'scenes': [{'idx': 0, 's': 6.5, 'grade': 'A+'},
             {'idx': 2, 's': 7.75, 'grade': 'S-'},
             {'idx': 6, 's': 7.25, 'grade': 'B-'},
             {'idx': 7, 's': 6, 'grade': 'B-'}],
  'validArcs': [{'start': 0, 'length': 6}, {'start': 6, 'length': 6}]},
 {'id': 'Spice and Wolf S3',
  'name': 'Spice and Wolf',
  'title': 'Spice and Wolf',
  'season': 'Season 3',
  'dropped': False,
  'unfinished': False,
  'n': 6,
  'scores': [5.25, 6, 7, 5.5, 6, 6.5],
  'official': 6,
  'scenes': [],
  'validArcs': [{'start': 0, 'length': 6}]},
 {'id': 'Akashic Records of Bastard Magic Instructor S1',
  'name': 'Akashic Records of Bastard Magic Instructor',
  'title': 'Akashic Records of Bastard Magic Instructor',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [8.25, 6, 6, 5.5, 5.5, 4.75, 7, 6, 6.25, 6, 4, 3.5],
  'official': 5.23,
  'scenes': [{'idx': 0, 's': 8.25, 'grade': 'A-'},
             {'idx': 6, 's': 7, 'grade': 'B'},
             {'idx': 7, 's': 6, 'grade': 'C+'}],
  'validArcs': [{'start': 0, 'length': 3},
                {'start': 3, 'length': 3},
                {'start': 6, 'length': 3},
                {'start': 9, 'length': 3}]},
 {'id': 'Nabari no Ou S1',
  'name': 'Nabari no Ou',
  'title': 'Nabari no Ou',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 26,
  'scores': [6.5,
             8,
             5.25,
             7,
             5.25,
             8,
             7,
             6.25,
             7.5,
             7.25,
             6.25,
             8.25,
             6,
             8,
             6.75,
             6.5,
             6.5,
             6.5,
             6,
             6,
             4.5,
             4.75,
             5.5,
             5.25,
             6.75,
             5.25],
  'official': 5.7,
  'scenes': [{'idx': 0, 's': 6.5, 'grade': 'C+'},
             {'idx': 5, 's': 8, 'grade': 'B+'},
             {'idx': 6, 's': 7, 'grade': 'B-'},
             {'idx': 11, 's': 8.25, 'grade': 'C+'},
             {'idx': 13, 's': 8, 'grade': 'A+'},
             {'idx': 14, 's': 6.75, 'grade': 'B'}],
  'validArcs': [{'start': 1, 'length': 4},
                {'start': 5, 'length': 3},
                {'start': 8, 'length': 3},
                {'start': 11, 'length': 4},
                {'start': 15, 'length': 11}]},
 {'id': 'The Melancholy of Haruhi Suzumiya S1',
  'name': 'The Melancholy of Haruhi Suzumiya',
  'title': 'The Melancholy of Haruhi Suzumiya',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 14,
  'scores': [7.25, 6, 7.75, 6.5, 9, 7.75, 6, 7.25, 4.5, 5.75, 5.5, 3, 7, 5],
  'official': 6.3,
  'scenes': [{'idx': 4, 's': 9, 'grade': 'B'}],
  'validArcs': [{'start': 0, 'length': 6}, {'start': 9, 'length': 2}]},
 {'id': 'The Melancholy of Haruhi Suzumiya S2',
  'name': 'The Melancholy of Haruhi Suzumiya',
  'title': 'The Melancholy of Haruhi Suzumiya',
  'season': 'Season 2',
  'dropped': False,
  'unfinished': False,
  'n': 14,
  'scores': [6.25, 5.5, 5, 5.25, 5, 6.5, 7.25, 7.75, 8.5, 7.75, 5, 4.25, 5.75, 5.75],
  'official': 5.61,
  'scenes': [{'idx': 4, 's': 5, 'grade': 'B+'}],
  'validArcs': []},
 {'id': 'The Melancholy of Haruhi Suzumiya Movie 1',
  'name': 'The Melancholy of Haruhi Suzumiya',
  'title': 'The Melancholy of Haruhi Suzumiya',
  'season': 'Movie 1',
  'dropped': False,
  'unfinished': False,
  'n': 7,
  'scores': [7.5, 9.5, 8.75, 9, 6, 8, 7.5],
  'official': 8.54,
  'scenes': [{'idx': 1, 's': 9.5, 'grade': 'B+'},
             {'idx': 3, 's': 9, 'grade': 'A+'},
             {'idx': 5, 's': 8, 'grade': 'A-'}],
  'validArcs': [{'start': 0, 'length': 7}]},
 {'id': 'Vatican Miracle Examiner S1',
  'name': 'Vatican Miracle Examiner',
  'title': 'Vatican Miracle Examiner',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [5, 6.75, 6.75, 5.25, 5.75, 5.25, 4.75, 3.5, 5.5, 5.75, 5.75, 5.5],
  'official': 4.96,
  'scenes': [],
  'validArcs': [{'start': 0, 'length': 4}, {'start': 5, 'length': 3}, {'start': 8, 'length': 3}]},
 {'id': 'Wistoria: Wand and Sword S1',
  'name': 'Wistoria: Wand and Sword',
  'title': 'Wistoria: Wand and Sword',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 12,
  'scores': [7.25, 7, 6.25, 5.5, 5.5, 6.25, 8.75, 4.75, 6.25, 6, 5.25, 6.25],
  'official': 6.05,
  'scenes': [{'idx': 1, 's': 7, 'grade': 'C+'},
             {'idx': 2, 's': 6.25, 'grade': 'C+'},
             {'idx': 6, 's': 8.75, 'grade': 'A'},
             {'idx': 11, 's': 6.25, 'grade': 'B'}],
  'validArcs': [{'start': 0, 'length': 3}, {'start': 3, 'length': 4}, {'start': 8, 'length': 3}]},
 {'id': 'Hajime no Ippo S1',
  'name': 'Hajime no Ippo',
  'title': 'Hajime no Ippo',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 13,
  'scores': [7.25, 8.25, 7, 6, 5.75, 6.5, 5.75, 5.5, 6, 7.75, 6.5, 4, 4],
  'official': 5.17,
  'scenes': [{'idx': 9, 's': 7.75, 'grade': 'A'}],
  'validArcs': [{'start': 0, 'length': 7}, {'start': 7, 'length': 4}, {'start': 11, 'length': 2}]},
 {'id': 'Perfect Blue Movie 1',
  'name': 'Perfect Blue',
  'title': 'Perfect Blue',
  'season': 'Movie 1',
  'dropped': False,
  'unfinished': False,
  'n': 3,
  'scores': [6.5, 7.5, 9.5],
  'official': 7.83,
  'scenes': [{'idx': 1, 's': 7.5, 'grade': 'B'}, {'idx': 2, 's': 9.5, 'grade': 'A+'}],
  'validArcs': [{'start': 0, 'length': 3}]},
 {'id': 'Please Put Them On; Takamine-san S1',
  'name': 'Please Put Them On; Takamine-san [DROPPED]',
  'title': 'Please Put Them On; Takamine-san',
  'season': 'Season 1',
  'dropped': True,
  'unfinished': True,
  'n': 4,
  'scores': [6.25, 4.25, 4, 3],
  'official': 3.08,
  'scenes': [],
  'validArcs': [{'start': 0, 'length': 4}]},
 {'id': 'Log Horizon S1',
  'name': 'Log Horizon',
  'title': 'Log Horizon',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 25,
  'scores': [6.25,
             5.75,
             6.75,
             6,
             4.75,
             7,
             4.5,
             5.25,
             5,
             5.25,
             5,
             5.75,
             6.75,
             7.75,
             5.5,
             6,
             5.75,
             6.25,
             5.25,
             5.5,
             6,
             2.75,
             2.25,
             4.25,
             6],
  'official': 5.5,
  'scenes': [],
  'validArcs': [{'start': 0, 'length': 5},
                {'start': 5, 'length': 5},
                {'start': 10, 'length': 10},
                {'start': 20, 'length': 3},
                {'start': 23, 'length': 2}]},
 {'id': 'Log Horizon S2',
  'name': 'Log Horizon',
  'title': 'Log Horizon',
  'season': 'Season 2',
  'dropped': False,
  'unfinished': False,
  'n': 25,
  'scores': [5.5,
             5.75,
             6.25,
             3,
             5.5,
             5,
             3.5,
             3.5,
             4.5,
             3,
             4.5,
             5,
             3,
             4,
             4,
             4,
             4,
             4,
             3.5,
             3.75,
             4,
             6.25,
             6.25,
             4,
             3],
  'official': 3.85,
  'scenes': [{'idx': 4, 's': 5.5, 'grade': 'C+'}, {'idx': 5, 's': 5, 'grade': 'C+'}],
  'validArcs': []},
 {'id': 'Yahari Ore no Seishun Rabukome wa Machigatteiru S1',
  'name': 'Yahari Ore no Seishun Rabukome wa Machigatteiru',
  'title': 'Yahari Ore no Seishun Rabukome wa Machigatteiru',
  'season': 'Season 1',
  'dropped': False,
  'unfinished': False,
  'n': 13,
  'scores': [8.25, 7, 4.5, 3.5, 7.5, 7.25, 8.5, 6, 6.5, 7.75, 6.75, 7.25, 8],
  'official': 6.8,
  'scenes': [{'idx': 4, 's': 7.5, 'grade': 'B'}, {'idx': 12, 's': 8, 'grade': 'B+'}],
  'validArcs': [{'start': 0, 'length': 6}, {'start': 6, 'length': 2}, {'start': 8, 'length': 4}]},
 {'id': 'Yahari Ore no Seishun Rabukome wa Machigatteiru S2',
  'name': 'Yahari Ore no Seishun Rabukome wa Machigatteiru',
  'title': 'Yahari Ore no Seishun Rabukome wa Machigatteiru',
  'season': 'Season 2',
  'dropped': False,
  'unfinished': False,
  'n': 14,
  'scores': [7, 8.25, 9, 8.25, 7.25, 9, 8.5, 9.25, 9, 6.5, 6.75, 7, 8, 6.5],
  'official': 8.38,
  'scenes': [{'idx': 0, 's': 7, 'grade': 'B'},
             {'idx': 1, 's': 8.25, 'grade': 'C'},
             {'idx': 3, 's': 8.25, 'grade': 'B+'},
             {'idx': 7, 's': 9.25, 'grade': 'S'}],
  'validArcs': [{'start': 0, 'length': 2}, {'start': 2, 'length': 8}, {'start': 11, 'length': 2}]},
 {'id': 'Yahari Ore no Seishun Rabukome wa Machigatteiru S3',
  'name': 'Yahari Ore no Seishun Rabukome wa Machigatteiru',
  'title': 'Yahari Ore no Seishun Rabukome wa Machigatteiru',
  'season': 'Season 3',
  'dropped': False,
  'unfinished': False,
  'n': 2,
  'scores': [6.25, 7.5],
  'official': 4.88,
  'scenes': [],
  'validArcs': [{'start': 0, 'length': 2}]}]


if __name__ == "__main__":
    sys.exit(main())

