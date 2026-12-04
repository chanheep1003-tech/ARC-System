#!/usr/bin/env python3
"""Measure <보기> combo design in real exam text dumps (evidence for ARC_N_BALANCE_GATE_V1.1 §20).

Usage: python tooling/n/exam_combo_study.py '[["label", "questions.txt", "answers.txt"], ...]'
Text comes from the exam PDF (e.g. PyMuPDF page.get_text()). Prints one JSON row per combo item.
"""
import itertools, re, sys, json, glob, os
from collections import Counter, defaultdict

L = "ㄱㄴㄷㄹㅁ"
CIRC = "①②③④⑤"


def items_of(text):
    # split on item numbers at line start: "12. " (not "12.5")
    parts = re.split(r"\n(?=(\d{1,2})\.\s+\S)", "\n" + text)
    out = {}
    i = 1
    while i < len(parts):
        num = int(parts[i]); body = parts[i + 1]
        i += 2
        if num not in out and 1 <= num <= 50:
            out[num] = body
    return out


def parse_combo(body):
    if not re.search(r"보\s*기", body):
        return None
    opts = {}
    for m in re.finditer(r"([①②③④⑤])\s*([ㄱㄴㄷㄹㅁ](?:\s*,\s*[ㄱㄴㄷㄹㅁ])*)\s*(?=\n|$|[①②③④⑤])", body):
        idx = CIRC.index(m.group(1))
        if idx not in opts:
            opts[idx] = frozenset(re.findall("[ㄱㄴㄷㄹㅁ]", m.group(2)))
    if len(opts) != 5:
        return None
    stm = sorted(set().union(*opts.values()), key=L.index)
    n = len(stm)
    if n < 3:
        return None
    combos = [opts[k] for k in range(5)]
    stem = body[:200]
    pts = re.search(r"\[(\d(?:\.\d)?)점\]", body)
    return {"n": n, "combos": combos, "points": float(pts.group(1)) if pts else None,
            "neg": bool(re.search(r"않은\s*것만을|옳지\s*않은", body[:300]))}


def metrics(n, combos, key):
    stm = L[:n]
    decisive = None
    for r in range(n + 1):
        for sub in itertools.combinations(stm, r):
            if sum(1 for c in combos if all((s in c) == (s in key) for s in sub)) == 1:
                decisive = r; break
        if decisive is not None:
            break
    near = sum(1 for c in combos if c != key and len(c ^ key) == 1)
    # easiest-statement residual: for each single statement judged, how many options remain
    resid = {s: sum(1 for c in combos if (s in c) == (s in key)) for s in stm}
    # average decisive over the order a student might judge (all permutations): expected statements judged
    exp = []
    for perm in itertools.permutations(stm):
        alive = list(combos)
        for k, s in enumerate(perm, 1):
            alive = [c for c in alive if (s in c) == (s in key)]
            if len(alive) == 1:
                exp.append(k); break
        else:
            exp.append(n)
    return decisive, near, resid, sum(exp) / len(exp), max(exp)


def answers_of(text):
    keys = {}
    # "01. ②" or "1\n①" or "12 ④"
    for m in re.finditer(r"(?<!\d)(\d{1,2})\s*[.\)]?\s*\n?\s*([①②③④⑤])", text):
        k = int(m.group(1))
        if k not in keys and 1 <= k <= 50:
            keys[k] = CIRC.index(m.group(2)) + 1
    return keys


def template(combos):
    return " / ".join("".join(sorted(c, key=L.index)) for c in combos)


if __name__ == "__main__":
    pairs = json.loads(sys.argv[1])  # [[label, qfile, afile], ...]
    rows = []
    for label, qf, af in pairs:
        qt = open(qf).read(); at = open(af).read() if af else ""
        keys = answers_of(at)
        for num, body in items_of(qt).items():
            c = parse_combo(body)
            if not c:
                continue
            ans = keys.get(num)
            r = {"paper": label, "item": num, **{k: v for k, v in c.items() if k != "combos"},
                 "template": template(c["combos"]), "answer": ans}
            if ans:
                key = c["combos"][ans - 1]
                d, near, resid, exp, mx = metrics(c["n"], c["combos"], key)
                r.update(key="".join(sorted(key, key=L.index)), key_size=len(key), decisive=d, near=near,
                         exp_judged=round(exp, 2), worst=mx, min_resid=min(resid.values()))
            rows.append(r)
    print(json.dumps(rows, ensure_ascii=False))
