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
              "DEFINITION_DRIFT", "HALF_TRUE", "FOCUS_SHIFT",
              # §20 (평가원·학평 study 2026-12-04): direction flip, numeric slip, documented misconception
              "DIRECTION_FLIP", "NUMERIC_SLIP", "MISCONCEPTION"}
FEATURES = {"MULTI_SOURCE", "UNSEEN_CASE", "CONDITION_CHANGE", "HIDDEN_KNOWLEDGE", "DATA_COMPUTE",
            "IDENTIFY_THEN_APPLY", "CROSS_COMPARE", "NEAR_MISS_COMBO",
            # §21 (school-exam study 2026-12-04): what the top-weighted items of hard schools are made of
            "CROSS_UNIT", "EXTERNAL_SOURCE", "PERIOD_BETWEEN"}
D4_CORE_FEATURES = {"HIDDEN_KNOWLEDGE", "UNSEEN_CASE", "CONDITION_CHANGE", "DATA_COMPUTE",
                    "CROSS_UNIT", "EXTERNAL_SOURCE", "PERIOD_BETWEEN"}
ADV_SET_FEATURES = {"MULTI_SOURCE", "UNSEEN_CASE", "CONDITION_CHANGE"}
KEY_TRANSFORMS = {"HIDDEN_KNOWLEDGE", "UNSEEN_CASE", "LINKED_CONCLUSION", "DATA_RESULT"}
ECHO_THRESHOLD = 0.45
SIMPLE_ITEM_MAX_SHARE = 0.30
# §20 calibration from 평가원/학평 papers (see quality/evidence/ARC_N_PYUNGGA_OPTION_STUDY_20261204.md)
STATEMENT_LEVELS = {"EASY", "MID", "HARD"}
HIDDEN_MAPPING_MIN_SHARE = 0.25      # SCI 32%, SOC (A~C 중 하나 + 익명 갑·을) in real papers
NOT_STATED_MAX_SHARE = 0.15          # 해설 says "알 수 없다/언급 없음" for <5% of wrong options
KOR_NEG_STEM_BAND = (0.30, 0.65)     # 평가원 국어 36-48%; hard-school 내신 국어 42-75% (§21-4)
ANSWER_POSITION_BAND = (0.12, 0.28)  # 평가원 국어 15.5-20.2% per position
KEY_LONGEST_MAX_SHARE = 0.35         # 평가원 국어: key is the longest option in 29% of items
COMBO_TRUE_SHARE_BAND = (0.40, 0.75)  # 통합과학 62%, 통합사회 52% of <보기> statements are true
COMBO_TEMPLATE_MAX_SHARE = 0.80      # 학평 통합사회 uses ㄱㄴ/ㄱㄷ/ㄴㄷ/ㄴㄹ/ㄷㄹ in 78%
REFUTE_TYPES = {"CONTRADICTED", "OVERREACH", "NOT_STATED"}
ERROR_LOCI = {"PREMISE", "LINK"}
# §21 calibration from hard-school 내신 papers (see quality/evidence/ARC_N_SCHOOL_EXAM_STUDY_20261204.md)
SCHOOL_TOP_FEATURES = {
    "KOR": {"EXTERNAL_SOURCE", "DATA_COMPUTE", "CROSS_COMPARE"},
    "SCI": {"CROSS_UNIT", "DATA_COMPUTE", "CONDITION_CHANGE"},
    "SOC": {"CROSS_UNIT", "DATA_COMPUTE", "MULTI_SOURCE"},
    "HIS": {"PERIOD_BETWEEN", "MULTI_SOURCE"},
    "ENG": {"EXTERNAL_SOURCE", "MULTI_SOURCE", "CONDITION_CHANGE"},
}
ENG_SCHOOL_FORMATS = {"TWO_ANSWER", "NOWHERE_FIT", "EN_EN_DEFINITION", "GRAMMAR_CONTEXT_MIX", "REFERENT_ODD"}
TOP_POINT_ITEMS = 3                  # the 3 highest-point MCQ items must be D4+ (보인고 국어 4.1-4.9 vs 2.x)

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
                                     "SECOND_BEST_MISSING", "KEY_IS_MAX_ECHO", "LINK_ERROR_SHORT",
                                     "DISTRACTOR_UNREFUTABLE", "ANSWER_POSITION_SKEW", "KEY_LONGEST_BIAS",
                                     "KOR_NEG_STEM_OUT_OF_BAND", "ENG_SCHOOL_FORMAT_SHORT"},
    "ARC_N_ITEM_COMPLEXITY": {"COMPLEXITY_MISSING", "FAKE_D3_COMPLEXITY", "FAKE_D4_COMPLEXITY", "FAKE_D5_COMPLEXITY",
                              "IDENTIFY_ONLY_OVERRATED", "SIMPLE_ITEM_OVERUSE", "ADVANCED_TOO_SIMPLE",
                              "ADVANCED_SET_TOO_SIMPLE", "HIDDEN_MAPPING_SHORT", "SCHOOL_TOP_ITEM_PLAIN",
                              "POINT_WEIGHT_MISMATCH"},
    "ARC_N_COMBO_DESIGN": {"COMBO_DECIDED_TOO_EARLY", "COMBO_STATEMENT_DEAD", "SINGLE_STATEMENT_COLLAPSE",
                           "COMBO_TEMPLATE_MONOTONE", "COMBO_KEY_SIZE_MONOTONE", "COMBO_TRUE_TOO_OBVIOUS",
                           "COMBO_KEY_MISMATCH", "COMBO_INVALID", "HARD_STATEMENT_AVOIDABLE",
                           "STATEMENT_LEVEL_MISSING", "COMBO_TRUTH_SKEW"},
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


def combo_metrics(truth: list[bool], combos: list[set[str]]) -> dict[str, Any]:
    """§19/§20: fewest statements a lucky student must judge, every such minimal subset, near-miss/appearance stats."""
    stm = LETTERS[:len(truth)]
    key = {s for s, v in zip(stm, truth) if v}
    decisive = None
    minimal: list[tuple[str, ...]] = []
    for r in range(len(stm) + 1):
        for sub in itertools.combinations(stm, r):
            if sum(1 for c in combos if all((s in c) == (s in key) for s in sub)) == 1:
                decisive = r
                minimal.append(sub)
        if decisive is not None:
            break
    near = sum(1 for c in combos if c != key and len(c ^ key) == 1)
    appear = {s: sum(1 for c in combos if s in c) for s in stm}
    return {"key": key, "decisive": decisive, "minimal_sets": minimal, "near_miss": near, "appear": appear}


def check_combos(mcq: list[dict[str, Any]], findings: list[dict[str, Any]]) -> dict[str, Any]:
    sizes = Counter()
    templates = Counter()
    true_count = stm_count = 0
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
        templates[frozenset(frozenset(c) for c in combos)] += 1
        true_count += len(key)
        stm_count += len(truth)
        d = str(it.get("actual_difficulty", "")).upper()
        level = int(d[1]) if d in DIFFICULTIES else 0
        k = len(truth)
        # §20-2: 평가원/학평 baseline is 2 decisive statements (178/178 real items); D5 with 4+ statements asks 3.
        need = 3 if (level >= 5 and k >= 4) else 2
        if (m["decisive"] or 0) < need:
            findings.append(finding("COMBO_DECIDED_TOO_EARLY", f"answer fixed after judging {m['decisive']} of {k} statements (< {need})", iid))
        if level >= 3 and m["near_miss"] < 1:
            findings.append(finding("COMBO_NEAR_MISS_SHORT", f"no option differs from the key by one statement", iid, "WARN"))
        dead = [s for s, n in m["appear"].items() if n < 1 or n > 4]
        if dead:
            findings.append(finding("COMBO_STATEMENT_DEAD", f"statements in no option or in all five: {dead}", iid))
        # §20-2: any single statement judged alone must leave >= 2 options (real papers: 100%).
        for s in LETTERS[:k]:
            left = sum(1 for c in combos if (s in c) == (s in key))
            if left < 2:
                findings.append(finding("SINGLE_STATEMENT_COLLAPSE", f"judging {s} alone leaves {left} option", iid))
                break
        # §20-3: statement ladder — the hard statement must sit in every shortest decisive path.
        levels = it.get("statement_level") or {}
        if level >= 3:
            lv = {s: str(levels.get(s, "")).upper() for s in LETTERS[:k]}
            if not isinstance(levels, dict) or any(v not in STATEMENT_LEVELS for v in lv.values()):
                findings.append(finding("STATEMENT_LEVEL_MISSING", "statement_level {ㄱ: EASY|MID|HARD, ...} required for D3+", iid))
            else:
                hard = {s for s, v in lv.items() if v == "HARD"}
                easy = [s for s, v in lv.items() if v == "EASY"]
                skip = [sub for sub in m["minimal_sets"] if not set(sub) & hard]
                if not hard or skip:
                    findings.append(finding("HARD_STATEMENT_AVOIDABLE",
                                            f"answer reachable without a HARD statement via {[''.join(x) for x in skip] or 'no HARD statement'}", iid))
                if level >= 4 and len(easy) > 1:
                    findings.append(finding("HARD_STATEMENT_AVOIDABLE", f"D4+ allows at most one EASY statement (got {easy})", iid))
            doubt = it.get("true_doubt") or {}
            if key and not any(str(doubt.get(s, "")).upper() == "HIGH" for s in key):
                findings.append(finding("COMBO_TRUE_TOO_OBVIOUS", "at least one true statement needs true_doubt: HIGH", iid))
    total = sum(sizes.values())
    if total >= 5 and max(sizes.values()) / total > COMBO_TEMPLATE_MAX_SHARE:
        findings.append(finding("COMBO_KEY_SIZE_MONOTONE", f"key sizes {dict(sizes)} concentrate on one size"))
    if total >= 5 and max(templates.values()) / total > COMBO_TEMPLATE_MAX_SHARE:
        findings.append(finding("COMBO_TEMPLATE_MONOTONE", f"one option template used in {max(templates.values())}/{total} combo items"))
    if total >= 5 and stm_count:
        share = true_count / stm_count
        lo, hi = COMBO_TRUE_SHARE_BAND
        if not lo <= share <= hi:
            findings.append(finding("COMBO_TRUTH_SKEW", f"true statements {true_count}/{stm_count} = {share:.0%} outside {lo:.0%}-{hi:.0%}"))
    return {"COMBO_ITEMS": total, "KEY_SIZES": dict(sizes), "TRUE_SHARE": round(true_count / stm_count, 3) if stm_count else None,
            "PER_ITEM": report}


def check_pyungga_patterns(mcq: list[dict[str, Any]], findings: list[dict[str, Any]], subject: str) -> dict[str, Any]:
    """§20 option-surface and set-level patterns calibrated on 평가원/학평 papers."""
    n = len(mcq)
    hidden = neg = longest = positioned = 0
    positions = Counter()
    refute = Counter()
    for it in mcq:
        iid = str(it.get("item_id", ""))
        d = str(it.get("actual_difficulty", "")).upper()
        level = int(d[1]) if d in DIFFICULTIES else 0
        hidden += bool(it.get("hidden_mapping"))
        neg += str(it.get("stem_polarity", "")).upper() == "NEGATIVE"
        ans = int(it.get("correct_option", it.get("answer", 0)) or 0)
        if ans in range(1, 6):
            positions[ans] += 1
            positioned += 1
        dist = it.get("distractors") if isinstance(it.get("distractors"), list) else []
        for x in dist:
            if isinstance(x, dict) and str(x.get("refute_type", "")).upper() in REFUTE_TYPES:
                refute[str(x["refute_type"]).upper()] += 1
        # §20-6 lexical lure: the key must not be the option that repeats the stimulus most.
        opts, stim = it.get("option_texts"), str(it.get("stimulus_text", ""))
        if isinstance(opts, list) and len(opts) == 5 and ans in range(1, 6):
            lengths = [len(re.sub(r"\s", "", str(o))) for o in opts]
            longest += lengths[ans - 1] == max(lengths) and lengths.count(max(lengths)) == 1
            if stim and level >= 3:
                echoes = [echo_score(str(o), stim) for o in opts]
                if echoes[ans - 1] > 0 and echoes[ans - 1] >= max(echoes):
                    findings.append(finding("KEY_IS_MAX_ECHO", f"key repeats the stimulus more than every distractor ({echoes[ans - 1]:.2f})", iid))
        # §20-5 premise-true / link-false distractors for D4+ inference items.
        if level >= 4 and str(it.get("option_form", "")).upper() == "PREMISE_INFERENCE":
            links = sum(1 for x in dist if isinstance(x, dict) and str(x.get("error_locus", "")).upper() == "LINK")
            if links < 2:
                findings.append(finding("LINK_ERROR_SHORT", f"{links} distractors keep an accurate premise and break the inference (< 2)", iid))
    out: dict[str, Any] = {"HIDDEN_MAPPING_SHARE": round(hidden / n, 3) if n else None}
    if n >= 10 and subject in {"SCI", "SOC"} and hidden / n < HIDDEN_MAPPING_MIN_SHARE:
        findings.append(finding("HIDDEN_MAPPING_SHORT", f"only {hidden}/{n} items hide the identity of A~C/(가)/갑·을 (< {HIDDEN_MAPPING_MIN_SHARE:.0%})"))
    if n >= 10 and subject == "KOR":
        lo, hi = KOR_NEG_STEM_BAND
        if not _within(neg, n, lo, hi, 1):
            findings.append(finding("KOR_NEG_STEM_OUT_OF_BAND", f"negative stems {neg}/{n} outside {lo:.0%}-{hi:.0%}"))
    if positioned >= 10:
        lo, hi = ANSWER_POSITION_BAND
        bad = {p: positions.get(p, 0) for p in range(1, 6) if not _within(positions.get(p, 0), positioned, lo, hi, 1)}
        if bad:
            findings.append(finding("ANSWER_POSITION_SKEW", f"answer positions {dict(sorted(positions.items()))} outside {lo:.0%}-{hi:.0%}"))
        if longest / positioned > KEY_LONGEST_MAX_SHARE:
            findings.append(finding("KEY_LONGEST_BIAS", f"key is the longest option in {longest}/{positioned} items"))
    total_ref = sum(refute.values())
    if total_ref >= 10 and refute["NOT_STATED"] / total_ref > NOT_STATED_MAX_SHARE:
        findings.append(finding("DISTRACTOR_UNREFUTABLE", f"{refute['NOT_STATED']}/{total_ref} distractors are only 'not stated' (> {NOT_STATED_MAX_SHARE:.0%})"))
    out["REFUTE_TYPES"] = dict(refute)
    out["ANSWER_POSITIONS"] = dict(sorted(positions.items()))
    return out


def check_school_patterns(mcq: list[dict[str, Any]], findings: list[dict[str, Any]], subject: str) -> dict[str, Any]:
    """§21 patterns calibrated on hard-school 내신 papers (top-weighted items, point weighting, ENG formats)."""
    n = len(mcq)
    top = SCHOOL_TOP_FEATURES.get(subject, set())
    for it in mcq:
        if str(it.get("actual_difficulty", "")).upper() != "D5" or not top:
            continue
        feats = {str(f).upper() for f in it.get("complexity_features") or []}
        if not feats & top:
            findings.append(finding("SCHOOL_TOP_ITEM_PLAIN",
                                    f"D5 item uses none of the {subject} top-item features {sorted(top)}", str(it.get("item_id", ""))))
    pointed = []
    for it in mcq:
        try:
            pointed.append((float(it["points"]), str(it.get("actual_difficulty", "")).upper(), str(it.get("item_id", ""))))
        except (KeyError, TypeError, ValueError):
            pass
    out: dict[str, Any] = {}
    if n >= 10 and len(pointed) == n and len({p for p, _, _ in pointed}) > 1:
        ranked = sorted(pointed, key=lambda x: -x[0])
        cut = ranked[TOP_POINT_ITEMS - 1][0]
        low = [iid for p, d, iid in ranked if p >= cut and d not in {"D4", "D5"}]
        easy = [p for p, d, _ in pointed if d in {"D1", "D2"}]
        hard = [p for p, d, _ in pointed if d in {"D4", "D5"}]
        if low:
            findings.append(finding("POINT_WEIGHT_MISMATCH", f"top-point items {low} are below D4"))
        if easy and hard and sum(hard) / len(hard) <= sum(easy) / len(easy):
            findings.append(finding("POINT_WEIGHT_MISMATCH", "D4+ items do not carry more points on average than D1-D2"))
        out["TOP_POINTS"] = [iid for _, _, iid in ranked[:TOP_POINT_ITEMS]]
    if subject == "ENG" and n >= 10:
        fmts = Counter(str(it.get("school_format", "")).upper() for it in mcq)
        used = sorted(f for f in fmts if f in ENG_SCHOOL_FORMATS)
        out["ENG_SCHOOL_FORMATS"] = used
        if not used:
            findings.append(finding("ENG_SCHOOL_FORMAT_SHORT",
                                    f"no school-only format among {sorted(ENG_SCHOOL_FORMATS)}", severity="WARN"))
    return out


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
    pattern_report = check_pyungga_patterns(mcq, findings, subject)
    school_report = check_school_patterns(mcq, findings, subject)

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
            "PYUNGGA_PATTERNS": pattern_report,
            "SCHOOL_PATTERNS": school_report,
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
