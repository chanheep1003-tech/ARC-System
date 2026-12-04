#!/usr/bin/env python3
"""Deterministic ARC N balance / level / flow / axis-variation gate (ARC_N_BALANCE_GATE_V1.1)."""
from __future__ import annotations

import argparse
import itertools
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

DIFFICULTIES = ("D1", "D2", "D3", "D4", "D5")
CORE = "CORE_EXAM_POINT"
ADVANCED = "ADVANCED_DISCRIMINATION"

# N_LEVEL bands for ENG/SOC/SCI (KOR follows its V1-V6 level policy). Shares of MCQ items.
LEVEL_BANDS: dict[str, dict[str, tuple[float, float]]] = {
    "BASIC": {"D1": (0.00, 0.15), "D2": (0.30, 0.45), "D3": (0.30, 0.45), "D4": (0.05, 0.15), "D5": (0.00, 0.00),
              "ADVANCED": (0.20, 0.25)},
    "STANDARD": {"D1": (0.00, 0.10), "D2": (0.25, 0.35), "D3": (0.35, 0.45), "D4": (0.15, 0.25), "D5": (0.00, 0.05),
                 "ADVANCED": (0.20, 0.30)},
    "TOP": {"D1": (0.00, 0.00), "D2": (0.10, 0.20), "D3": (0.35, 0.50), "D4": (0.25, 0.40), "D5": (0.05, 0.10),
            "ADVANCED": (0.30, 0.40)},
}
LEVEL_BAND_SLACK_ITEMS = 1
MONOCULTURE_MAX_SHARE = 0.60
OBSERVABILITY_BLOCKLIST = ("이해했는가", "이해하는가", "적절히", "잘 썼", "충분히")

ERROR_AXES = {"SCOPE_SHIFT", "CONDITION_SWAP", "CAUSE_EFFECT_SWAP", "SUBJECT_SWAP", "TIME_ORDER", "RELATION_SWAP",
              "DEFINITION_DRIFT", "HALF_TRUE", "FOCUS_SHIFT"}
FEATURES = {"MULTI_SOURCE", "UNSEEN_CASE", "CONDITION_CHANGE", "HIDDEN_KNOWLEDGE", "DATA_COMPUTE",
            "IDENTIFY_THEN_APPLY", "CROSS_COMPARE", "NEAR_MISS_COMBO"}
D4_CORE_FEATURES = {"HIDDEN_KNOWLEDGE", "UNSEEN_CASE", "CONDITION_CHANGE", "DATA_COMPUTE"}
ADV_SET_FEATURES = {"MULTI_SOURCE", "UNSEEN_CASE", "CONDITION_CHANGE"}
KEY_TRANSFORMS = {"HIDDEN_KNOWLEDGE", "UNSEEN_CASE", "LINKED_CONCLUSION", "DATA_RESULT"}
ECHO_THRESHOLD = 0.45
SIMPLE_ITEM_MAX_SHARE = 0.30

GATE_CODES = {
    "ARC_N_BALANCE_GATE": {"CORE_RATE_OUT_OF_RANGE", "ADVANCED_RATE_OUT_OF_RANGE", "CORE_AXIS_MISSING",
                           "CORE_EVIDENCE_MISSING", "ADVANCED_MECHANISM_MISSING", "LAYER_INVALID"},
    "ARC_N_LEVEL_BAND": {"LEVEL_INVALID", "LEVEL_BAND_OUT_OF_RANGE", "DIFFICULTY_MONOCULTURE",
                         "DIFFICULTY_RANGE_NARROW", "DIFFICULTY_INVALID"},
    "ARC_N_SET_FLOW": {"SET_OPENS_WITH_ADVANCED", "ADVANCED_FRONT_LOADED", "ADVANCED_TAIL_ONLY", "HARD_RUN"},
    "ARC_N_AXIS_VARIATION": {"AXIS_ANGLE_REPEAT", "AXIS_SINGLE_ANGLE", "ADVANCED_ORPHAN", "TASK_FORM_MISSING"},
    "ARC_N_OPTION_COMPETITIVENESS": {"OPTION_AUDIT_MISSING", "KEY_ECHOES_STIMULUS", "KEY_TRANSFORM_MISSING",
                                     "STIMULUS_CONTRADICTION_GIVEAWAY", "DISTRACTOR_AXIS_CLONE", "DISTRACTOR_AXIS_NARROW",
                                     "DISTRACTOR_ATTRACTIVENESS_SHORT", "SCOPE_KNOWLEDGE_DISTRACTOR_SHORT",
                                     "SECOND_BEST_MISSING"},
    "ARC_N_ITEM_COMPLEXITY": {"COMPLEXITY_MISSING", "FAKE_D3_COMPLEXITY", "FAKE_D4_COMPLEXITY", "FAKE_D5_COMPLEXITY",
                              "IDENTIFY_ONLY_OVERRATED", "SIMPLE_ITEM_OVERUSE", "ADVANCED_TOO_SIMPLE",
                              "ADVANCED_SET_TOO_SIMPLE"},
    "ARC_N_COMBO_DESIGN": {"COMBO_DECIDED_TOO_EARLY", "COMBO_NEAR_MISS_SHORT", "COMBO_STATEMENT_DEAD",
                           "SINGLE_STATEMENT_COLLAPSE", "COMBO_FIXED_TEMPLATE", "COMBO_KEY_SIZE_MONOTONE",
                           "COMBO_TRUE_TOO_OBVIOUS", "COMBO_KEY_MISMATCH", "COMBO_INVALID"},
    "ARC_N_CONSTRUCTED_RESPONSE": {"CR_FIELD_MISSING", "CR_ELEMENT_POINTS_MISMATCH", "CR_SCORING_ELEMENTS_SHORT",
                                   "CR_ELEMENT_UNOBSERVABLE"},
}


def load_payload(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    data = json.loads(text) if path.suffix.lower() == ".json" else yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError("ARC N profile must be a mapping")
    return data


def finding(code: str, message: str, item_id: str | None = None, severity: str = "FAIL") -> dict[str, Any]:
    out: dict[str, Any] = {"severity": severity, "code": code, "message": message}
    if item_id:
        out["item_id"] = item_id
    return out


def _within(count: int, n: int, lo: float, hi: float, slack: int = 0) -> bool:
    return lo * n - slack - 1e-9 <= count <= hi * n + slack + 1e-9


def _bigrams(text: str) -> set[str]:
    s = re.sub(r"[^0-9A-Za-z가-힣]", "", text)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def echo_score(key: str, stimulus: str) -> float:
    """Max character-bigram Jaccard between the key and any stimulus sentence (§16-1)."""
    k = _bigrams(key)
    best = 0.0
    for sent in re.split(r"(?<=[.?!다])\s+", stimulus):
        s = _bigrams(sent)
        if k and s:
            best = max(best, len(k & s) / len(k | s))
    return best


def check_options(mcq: list[dict[str, Any]], findings: list[dict[str, Any]]) -> None:
    """§16 option competitiveness."""
    for it in mcq:
        iid = str(it.get("item_id", ""))
        d = str(it.get("actual_difficulty", "")).upper()
        level = int(d[1]) if d in DIFFICULTIES else 0
        dist = it.get("distractors")
        if not isinstance(dist, list) or not dist or not all(isinstance(x, dict) for x in dist):
            findings.append(finding("OPTION_AUDIT_MISSING", "distractors[] audit (error_axis/attractiveness/...) required", iid))
            continue
        stim, key = str(it.get("stimulus_text", "")), str(it.get("key_text", ""))
        if stim and key:
            score = echo_score(key, stim)
            if score >= ECHO_THRESHOLD:
                findings.append(finding("KEY_ECHOES_STIMULUS", f"key repeats a stimulus sentence (bigram Jaccard {score:.2f})", iid))
        axes = Counter(str(x.get("error_axis", "")).upper() for x in dist)
        attract = Counter(str(x.get("attractiveness", "")).upper() for x in dist)
        giveaways = sum(1 for x in dist if x.get("contradicts_stimulus_text") is True)
        scope_needed = sum(1 for x in dist if x.get("needs_scope_knowledge") is True)
        if any(a not in ERROR_AXES for a in axes):
            findings.append(finding("OPTION_AUDIT_MISSING", f"unknown error_axis {sorted(a for a in axes if a not in ERROR_AXES)}", iid))
        if level >= 3:
            if str(it.get("key_transform", "")).upper() not in KEY_TRANSFORMS:
                findings.append(finding("KEY_TRANSFORM_MISSING", f"key_transform must be one of {sorted(KEY_TRANSFORMS)}", iid))
            if giveaways > 1:
                findings.append(finding("STIMULUS_CONTRADICTION_GIVEAWAY", f"{giveaways} distractors just negate the stimulus", iid))
            if axes and max(axes.values()) > 2:
                findings.append(finding("DISTRACTOR_AXIS_CLONE", f"one error axis used {max(axes.values())}x", iid))
            if len(dist) >= 4 and len(axes) < 3:
                findings.append(finding("DISTRACTOR_AXIS_NARROW", f"only {len(axes)} distinct error axes", iid))
            if not str(it.get("second_best_refutation", "")).strip() or not it.get("second_best_option"):
                findings.append(finding("SECOND_BEST_MISSING", "second_best_option + refutation required for D3+", iid))
        if level == 3 and (attract["HIGH"] < 1 or attract["LOW"] > 1):
            findings.append(finding("DISTRACTOR_ATTRACTIVENESS_SHORT", f"D3 needs HIGH>=1, LOW<=1 (got {dict(attract)})", iid))
        if level >= 4 and (attract["HIGH"] < 2 or attract["LOW"] > 0):
            findings.append(finding("DISTRACTOR_ATTRACTIVENESS_SHORT", f"D4+ needs HIGH>=2, LOW=0 (got {dict(attract)})", iid))
        need = 2 if level >= 4 else (1 if level == 3 else 0)
        if scope_needed < need:
            findings.append(finding("SCOPE_KNOWLEDGE_DISTRACTOR_SHORT", f"{scope_needed} distractors need scope knowledge < {need}", iid))


def check_complexity(mcq: list[dict[str, Any]], findings: list[dict[str, Any]], set_intent: str) -> None:
    """§17 item complexity."""
    simple = 0
    adv_rich = adv_total = 0
    hard_total = hard_rich = 0
    for it in mcq:
        iid = str(it.get("item_id", ""))
        d = str(it.get("actual_difficulty", "")).upper()
        feats = it.get("complexity_features")
        if not isinstance(feats, list):
            findings.append(finding("COMPLEXITY_MISSING", "complexity_features list required", iid))
            continue
        fs = {str(f).upper() for f in feats} & FEATURES
        steps = int(it.get("reasoning_steps", 1) or 1)
        if fs <= {"IDENTIFY_THEN_APPLY"} and d in {"D3", "D4", "D5"}:
            findings.append(finding("IDENTIFY_ONLY_OVERRATED", f"identify-then-apply only item labelled {d} (max D2)", iid))
        elif d == "D3" and len(fs) < 1:
            findings.append(finding("FAKE_D3_COMPLEXITY", "D3 needs >=1 complexity feature", iid))
        elif d == "D4" and (len(fs) < 2 or not fs & D4_CORE_FEATURES):
            findings.append(finding("FAKE_D4_COMPLEXITY", f"D4 needs >=2 features incl. one of {sorted(D4_CORE_FEATURES)}", iid))
        elif d == "D5" and (len(fs) < 3 or steps < 3):
            findings.append(finding("FAKE_D5_COMPLEXITY", "D5 needs >=3 features and >=3 reasoning steps", iid))
        if len(fs - {"IDENTIFY_THEN_APPLY"}) <= 1 and str(it.get("question_task_form", "")).upper() == "SINGLE_BEST_STATEMENT" \
                and "MULTI_SOURCE" not in fs:
            simple += 1
        if str(it.get("arc_n_layer", "")).upper() == ADVANCED:
            adv_total += 1
            adv_rich += len(fs) >= 2
        if d in {"D4", "D5"}:
            hard_total += 1
            hard_rich += bool(fs & ADV_SET_FEATURES)
    n = len(mcq)
    if n >= 10 and simple / n > SIMPLE_ITEM_MAX_SHARE:
        findings.append(finding("SIMPLE_ITEM_OVERUSE", f"{simple}/{n} single-stimulus best-statement items with <=1 feature"))
    if adv_total and adv_rich / adv_total < 0.60:
        findings.append(finding("ADVANCED_TOO_SIMPLE", f"only {adv_rich}/{adv_total} advanced items carry >=2 features"))
    if set_intent == "ADVANCED" and hard_total and hard_rich / hard_total < 0.70:
        findings.append(finding("ADVANCED_SET_TOO_SIMPLE", f"only {hard_rich}/{hard_total} D4+ items use MULTI_SOURCE/UNSEEN_CASE/CONDITION_CHANGE"))


LETTERS = "ㄱㄴㄷㄹㅁ"
FIXED_PAIR_TEMPLATE = {frozenset("ㄱㄴ"), frozenset("ㄱㄷ"), frozenset("ㄴㄷ"), frozenset("ㄴㄹ"), frozenset("ㄷㄹ")}


def combo_metrics(truth: list[bool], combos: list[set[str]]) -> dict[str, Any]:
    """§19: how many statements must be judged before one option remains, plus near-miss/dead-statement stats."""
    stm = LETTERS[:len(truth)]
    key = {s for s, v in zip(stm, truth) if v}
    decisive = None
    for r in range(len(stm) + 1):
        for sub in itertools.combinations(stm, r):
            if sum(1 for c in combos if all((s in c) == (s in key) for s in sub)) == 1:
                decisive = r
                break
        if decisive is not None:
            break
    near = sum(1 for c in combos if c != key and len(c ^ key) == 1)
    appear = {s: sum(1 for c in combos if s in c) for s in stm}
    return {"key": key, "decisive": decisive, "near_miss": near, "appear": appear}


def check_combos(mcq: list[dict[str, Any]], findings: list[dict[str, Any]]) -> dict[str, Any]:
    sizes = Counter()
    report = {}
    for it in mcq:
        if "box_truth" not in it and "option_combos" not in it:
            continue
        iid = str(it.get("item_id", ""))
        truth, raw = it.get("box_truth"), it.get("option_combos")
        if not isinstance(truth, list) or not isinstance(raw, list) or len(raw) != 5 or not 3 <= len(truth) <= 5:
            findings.append(finding("COMBO_INVALID", "box_truth (3-5 bools) and five option_combos required", iid))
            continue
        combos = [set(re.findall("[ㄱㄴㄷㄹㅁ]", str(c))) for c in raw]
        m = combo_metrics([bool(v) for v in truth], combos)
        report[iid] = {"decisive": m["decisive"], "near_miss": m["near_miss"]}
        key = m["key"]
        answer = int(it.get("correct_option", it.get("answer", 0)) or 0)
        if combos.count(key) != 1 or answer not in range(1, 6) or combos[answer - 1] != key:
            findings.append(finding("COMBO_KEY_MISMATCH", "box_truth key combo must appear exactly once, at the answer position", iid))
            continue
        sizes[len(key)] += 1
        d = str(it.get("actual_difficulty", "")).upper()
        level = int(d[1]) if d in DIFFICULTIES else 0
        k = len(truth)
        need = k if k == 3 else (4 if k == 5 and level >= 4 else 3)
        if level >= 3 and (m["decisive"] or 0) < need:
            findings.append(finding("COMBO_DECIDED_TOO_EARLY", f"answer fixed after judging {m['decisive']} of {k} statements (< {need})", iid))
        if level >= 3 and m["near_miss"] < 2:
            findings.append(finding("COMBO_NEAR_MISS_SHORT", f"{m['near_miss']} options differ from the key by one statement (< 2)", iid))
        dead = [s for s, n in m["appear"].items() if n < 2 or n > 4]
        if dead:
            findings.append(finding("COMBO_STATEMENT_DEAD", f"statements in <2 or >4 options: {dead}", iid))
        easiest = str(it.get("easiest_statement", "")).strip()
        if level >= 3:
            if easiest not in LETTERS[:k] or not easiest:
                findings.append(finding("SINGLE_STATEMENT_COLLAPSE", "easiest_statement must be recorded", iid))
            else:
                left = sum(1 for c in combos if (easiest in c) == (easiest in key))
                if left < 3:
                    findings.append(finding("SINGLE_STATEMENT_COLLAPSE", f"judging {easiest} alone leaves {left} options", iid))
        if {frozenset(c) for c in combos} == FIXED_PAIR_TEMPLATE:
            findings.append(finding("COMBO_FIXED_TEMPLATE", "fixed ㄱㄴ/ㄱㄷ/ㄴㄷ/ㄴㄹ/ㄷㄹ template", iid))
        doubt = it.get("true_doubt") or {}
        if level >= 3 and not any(str(doubt.get(s, "")).upper() == "HIGH" for s in key):
            findings.append(finding("COMBO_TRUE_TOO_OBVIOUS", "at least one true statement needs true_doubt: HIGH", iid))
    total = sum(sizes.values())
    if total >= 5 and max(sizes.values()) / total > 0.70:
        findings.append(finding("COMBO_KEY_SIZE_MONOTONE", f"key sizes {dict(sizes)} concentrate on one size"))
    return {"COMBO_ITEMS": total, "KEY_SIZES": dict(sizes), "PER_ITEM": report}


def check_constructed(items: list[dict[str, Any]], findings: list[dict[str, Any]], prefix: str = "CR") -> None:
    for it in items:
        iid = str(it.get("item_id", "CR"))
        missing = [f for f in ("points", "conditions", "model_answer", "scoring_elements", "partial_credit")
                   if it.get(f) in (None, "", [])]
        if missing:
            findings.append(finding(f"{prefix}_FIELD_MISSING", f"missing: {', '.join(missing)}", iid))
            continue
        elements = it["scoring_elements"]
        if not isinstance(elements, list) or not all(isinstance(e, dict) for e in elements):
            findings.append(finding(f"{prefix}_FIELD_MISSING", "scoring_elements must be a list of mappings", iid))
            continue
        total = round(sum(float(e.get("points", 0) or 0) for e in elements), 2)
        if abs(total - float(it["points"])) > 0.01:
            findings.append(finding(f"{prefix}_ELEMENT_POINTS_MISMATCH", f"elements {total} != points {it['points']}", iid))
        if float(it["points"]) >= 4 and len(elements) < 2:
            findings.append(finding(f"{prefix}_SCORING_ELEMENTS_SHORT", "points>=4 requires >=2 scoring elements", iid))
        for e in elements:
            text = str(e.get("element", "")).strip()
            if not text or any(word in text for word in OBSERVABILITY_BLOCKLIST):
                findings.append(finding(f"{prefix}_ELEMENT_UNOBSERVABLE", f"element not observable in an answer: {text!r}", iid))


def analyze(data: dict[str, Any]) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    if str(data.get("product_mode", "")).upper() != "ARC_N":
        findings.append(finding("PRODUCT_MODE_INVALID", "product_mode must be ARC_N"))
    subject = str(data.get("subject", "")).upper()
    raw_items = data.get("items") if isinstance(data.get("items"), list) else []
    items = [it for it in raw_items if isinstance(it, dict)]
    mcq = [it for it in items if str(it.get("format", "MCQ")).upper() == "MCQ"]
    cr = [it for it in items if str(it.get("format", "MCQ")).upper() == "CR"]
    n = len(mcq)
    override = str(data.get("balance_override_reason", "")).strip()

    # --- §2-§3 balance + blueprint fields
    layers = []
    for it in mcq:
        iid = str(it.get("item_id", ""))
        layer = str(it.get("arc_n_layer", "")).upper()
        layers.append(layer)
        if layer not in {CORE, ADVANCED}:
            findings.append(finding("LAYER_INVALID", "arc_n_layer must be CORE_EXAM_POINT or ADVANCED_DISCRIMINATION", iid))
        if layer == CORE:
            if not str(it.get("core_exam_axis", "")).strip():
                findings.append(finding("CORE_AXIS_MISSING", "CORE item needs core_exam_axis", iid))
            if not str(it.get("core_exam_evidence", "")).strip():
                findings.append(finding("CORE_EVIDENCE_MISSING", "CORE item needs core_exam_evidence", iid))
        if layer == ADVANCED and not str(it.get("advanced_reasoning_mechanism", "")).strip():
            findings.append(finding("ADVANCED_MECHANISM_MISSING", "ADVANCED item needs advanced_reasoning_mechanism", iid))

    level = str(data.get("n_level", "STANDARD") or "STANDARD").upper()
    uses_level = subject != "KOR"
    if uses_level and level not in LEVEL_BANDS:
        findings.append(finding("LEVEL_INVALID", f"n_level must be one of {sorted(LEVEL_BANDS)}"))
        level = "STANDARD"
    adv_count = layers.count(ADVANCED)
    core_count = layers.count(CORE)
    if n:
        adv_lo, adv_hi = LEVEL_BANDS[level]["ADVANCED"] if uses_level else (0.20, 0.30)
        if not _within(adv_count, n, adv_lo, adv_hi, LEVEL_BAND_SLACK_ITEMS if n < 20 else 0) and not override:
            findings.append(finding("ADVANCED_RATE_OUT_OF_RANGE", f"advanced {adv_count}/{n} outside {adv_lo:.2f}-{adv_hi:.2f}"))
        core_lo, core_hi = 1 - adv_hi, 1 - adv_lo
        if not _within(core_count, n, core_lo, core_hi, LEVEL_BAND_SLACK_ITEMS if n < 20 else 0) and not override:
            findings.append(finding("CORE_RATE_OUT_OF_RANGE", f"core {core_count}/{n} outside {core_lo:.2f}-{core_hi:.2f}"))

    # --- §10-§11 level bands + monoculture
    diffs = []
    for it in mcq:
        d = str(it.get("actual_difficulty", "")).upper()
        if d not in DIFFICULTIES:
            findings.append(finding("DIFFICULTY_INVALID", "actual_difficulty must be D1-D5", str(it.get("item_id", ""))))
        diffs.append(d)
    counts = Counter(d for d in diffs if d in DIFFICULTIES)
    if uses_level and n:
        for d in DIFFICULTIES:
            lo, hi = LEVEL_BANDS[level][d]
            if not _within(counts.get(d, 0), n, lo, hi, LEVEL_BAND_SLACK_ITEMS):
                findings.append(finding("LEVEL_BAND_OUT_OF_RANGE", f"{level} {d} {counts.get(d, 0)}/{n} outside {lo:.2f}-{hi:.2f}"))
    if n >= 10:
        top, top_count = (counts.most_common(1) or [("-", 0)])[0]
        if top_count / n > MONOCULTURE_MAX_SHARE:
            findings.append(finding("DIFFICULTY_MONOCULTURE", f"{top} is {top_count}/{n} (> {MONOCULTURE_MAX_SHARE:.0%})"))
        if len(counts) < 3:
            findings.append(finding("DIFFICULTY_RANGE_NARROW", f"only {len(counts)} difficulty levels used"))

    # --- §12 set flow
    if n >= 10:
        first = mcq[0]
        if layers[0] == ADVANCED or diffs[0] in {"D4", "D5"}:
            findings.append(finding("SET_OPENS_WITH_ADVANCED", "first item must not be ADVANCED or D4+", str(first.get("item_id", ""))))
        adv_pos = [i for i, layer in enumerate(layers) if layer == ADVANCED]
        if adv_pos:
            back = sum(1 for i in adv_pos if i >= n / 2)
            if back / len(adv_pos) < 0.60:
                findings.append(finding("ADVANCED_FRONT_LOADED", f"only {back}/{len(adv_pos)} advanced items in back half"))
            if len(adv_pos) >= 3 and all(i >= n - 3 for i in adv_pos):
                findings.append(finding("ADVANCED_TAIL_ONLY", "all advanced items sit in the last three slots"))
        run = 0
        for d in diffs:
            run = run + 1 if d in {"D4", "D5"} else 0
            if run >= 3:
                findings.append(finding("HARD_RUN", "three consecutive D4+ items"))
                break

    # --- §13 axis angle variation
    combo = Counter()
    axis_forms: dict[str, set[str]] = {}
    axis_count = Counter()
    core_axes = set()
    for it in mcq:
        iid = str(it.get("item_id", ""))
        axis = str(it.get("core_exam_axis", "")).strip()
        form = str(it.get("question_task_form", "")).strip().upper()
        if not form:
            findings.append(finding("TASK_FORM_MISSING", "question_task_form is required", iid))
        layer = str(it.get("arc_n_layer", "")).upper()
        if layer == CORE and axis:
            core_axes.add(axis)
        if axis:
            axis_count[axis] += 1
            axis_forms.setdefault(axis, set()).add(form)
            if form:
                combo[(axis, form)] += 1
    for (axis, form), c in combo.items():
        if c >= 3:
            findings.append(finding("AXIS_ANGLE_REPEAT", f"axis {axis!r} asked {c}x with {form}"))
    for axis, c in axis_count.items():
        if c >= 3 and len(axis_forms[axis] - {""}) < 2:
            findings.append(finding("AXIS_SINGLE_ANGLE", f"axis {axis!r} asked {c}x with one task form"))
    for it in mcq:
        if str(it.get("arc_n_layer", "")).upper() != ADVANCED:
            continue
        base = str(it.get("advanced_base_axis", "")).strip()
        if not base or base not in core_axes:
            findings.append(finding("ADVANCED_ORPHAN", f"advanced_base_axis {base!r} has no CORE item in the set",
                                    str(it.get("item_id", ""))))

    # --- §16-§17 option competitiveness + item complexity
    check_options(mcq, findings)
    check_complexity(mcq, findings, str(data.get("set_intent", "")).upper())
    combo_report = check_combos(mcq, findings)

    # --- §14 constructed response
    check_constructed(cr, findings, "CR")

    hard = [f for f in findings if f["severity"] == "FAIL"]
    gates = {name: ("FAIL" if any(f["code"] in codes for f in hard) else "PASS") for name, codes in GATE_CODES.items()}
    if not cr:
        gates["ARC_N_CONSTRUCTED_RESPONSE"] = "NOT_APPLICABLE"
    if not combo_report["COMBO_ITEMS"] and gates["ARC_N_COMBO_DESIGN"] == "PASS":
        gates["ARC_N_COMBO_DESIGN"] = "NOT_APPLICABLE"
    status = "FAIL" if hard else "PASS"
    return {
        "tool": "ARC_N_BALANCE_GATE_V1.1_EXEC",
        "status": status,
        "subject": subject or None,
        "n_level": level if uses_level else "KOR_VERSION_POLICY",
        "mcq_count": n,
        "cr_count": len(cr),
        "report": {
            "ARC_N_CORE_COUNT": core_count,
            "ARC_N_ADVANCED_COUNT": adv_count,
            "ARC_N_CORE_RATE": round(core_count / n, 4) if n else None,
            "ARC_N_ADVANCED_RATE": round(adv_count / n, 4) if n else None,
            "DIFFICULTY_DISTRIBUTION": {d: counts.get(d, 0) for d in DIFFICULTIES},
            "CORE_AXIS_DISTRIBUTION": dict(axis_count),
            "BALANCE_OVERRIDE_REASON": override or None,
            "COMBO_DESIGN": combo_report,
        },
        **gates,
        "ARC_N_RELEASE": "PASS" if status == "PASS" else "BLOCKED",
        "findings": findings,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("profile", type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    result = analyze(load_payload(args.profile))
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
