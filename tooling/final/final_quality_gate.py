#!/usr/bin/env python3
"""Deterministic ARC FINAL difficulty / item-quality / exam-blueprint gate V1.2."""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

DIFFICULTIES = {"D1", "D2", "D3", "D4", "D5"}
TIME_CLASSES = {"SHORT", "STANDARD", "LONG"}
# ARC internal structural estimate (minutes), not measured: ARC_FINAL_QUALITY_GATE_V1.2 §15.
TIME_MINUTES = {"MCQ": {"SHORT": 1.0, "STANDARD": 2.0, "LONG": 3.5}, "CR": {"SHORT": 2.0, "STANDARD": 3.5, "LONG": 5.0}}
CRQ_REQUIRED = ("points", "conditions", "model_answer", "scoring_elements", "partial_credit", "deductions", "accepted_variants")
UNOBSERVABLE_WORDS = ("이해했는가", "이해하는가", "적절히", "잘 썼", "충분히")
V12_CODES = {
    "BLUEPRINT_FIDELITY": {"BLUEPRINT_SELECTED_COUNT_MISMATCH", "BLUEPRINT_ESSAY_COUNT_MISMATCH", "BLUEPRINT_PART_MISMATCH"},
    "POINTS_DESIGN": {"POINTS_SUM_MISMATCH", "POINTS_STEP_INVALID", "POINTS_DIFFICULTY_INVERSION", "POINTS_MISSING"},
    "TIME_BUDGET": {"TIME_BUDGET_OVER", "TIME_BUDGET_UNDER"},
    "CONSTRUCTED_RESPONSE": {"CRQ_FIELD_MISSING", "CRQ_ELEMENT_POINTS_MISMATCH", "CRQ_SCORING_ELEMENTS_SHORT", "CRQ_ELEMENT_UNOBSERVABLE"},
    "JUDGMENT_AXIS": {"JUDGMENT_AXIS_REPEAT", "JUDGMENT_AXIS_MISSING", "ANSWER_POSITION_ZERO_SLOT", "ANSWER_POSITION_RUN"},
}
# §20 (2026-12-04): hard-school 내신 calibration, shared with ARC N gate §21
# (evidence: quality/evidence/ARC_N_SCHOOL_EXAM_STUDY_20261204.md)
SCHOOL_CODES = {"POINTS_TOP_NOT_HARD", "SCHOOL_TOP_ITEM_PLAIN", "COMBO_DECIDED_TOO_EARLY", "SINGLE_STATEMENT_COLLAPSE",
                "COMBO_KEY_MISMATCH", "KOR_NEG_STEM_OUT_OF_BAND", "HIDDEN_MAPPING_SHORT"}
_N_SPEC = importlib.util.spec_from_file_location("n_balance_gate", Path(__file__).resolve().parents[1] / "n" / "n_balance_gate.py")
N_GATE = importlib.util.module_from_spec(_N_SPEC)
assert _N_SPEC and _N_SPEC.loader
_N_SPEC.loader.exec_module(N_GATE)


def check_school(data: dict[str, Any], items: list[Any], findings: list[dict[str, Any]], warnings: list[dict[str, Any]]) -> str:
    """§20 school-exam patterns. Each check runs only when its fields are recorded, so older profiles keep passing."""
    rows = [it for it in items if isinstance(it, dict)]
    subject = str(data.get("subject", "")).upper()
    before = len(findings)
    checked = False
    # 20-2 top-point items are D4+ (hard schools put their killers on the highest decimal points)
    pts = []
    for it in rows:
        try:
            pts.append((float(it["points"]), str(it.get("actual_difficulty", "")).upper(), str(it.get("item_id", ""))))
        except (KeyError, TypeError, ValueError):
            pass
    if len(rows) >= 10 and len(pts) == len(rows) and len({p for p, _, _ in pts}) > 1:
        checked = True
        ranked = sorted(pts, key=lambda x: -x[0])
        cut = ranked[N_GATE.TOP_POINT_ITEMS - 1][0]
        low = [iid for p, d, iid in ranked if p >= cut and d not in {"D4", "D5"}]
        if low:
            findings.append(fail("POINTS_TOP_NOT_HARD", f"highest-point items {low} are below D4"))
    # 20-3 D5 material by subject
    top = N_GATE.SCHOOL_TOP_FEATURES.get(subject, set())
    for it in rows:
        if str(it.get("actual_difficulty", "")).upper() != "D5" or not top:
            continue
        feats = it.get("complexity_features")
        if not isinstance(feats, list):
            continue
        checked = True
        if not {str(f).upper() for f in feats} & top:
            findings.append(fail("SCHOOL_TOP_ITEM_PLAIN", f"D5 item uses none of {sorted(top)}", str(it.get("item_id", ""))))
    # 20-4 <보기> combos: 2 decisive statements, no single-statement collapse
    for it in rows:
        truth, raw = it.get("box_truth"), it.get("option_combos")
        if not isinstance(truth, list) or not isinstance(raw, list) or len(raw) != 5 or not 3 <= len(truth) <= 5:
            continue
        checked = True
        iid = str(it.get("item_id", ""))
        combos = [set(N_GATE.re.findall("[ㄱㄴㄷㄹㅁ]", str(c))) for c in raw]
        m = N_GATE.combo_metrics([bool(v) for v in truth], combos)
        key = m["key"]
        ans = int(it.get("correct_option", 0) or 0)
        if combos.count(key) != 1 or ans not in range(1, 6) or combos[ans - 1] != key:
            findings.append(fail("COMBO_KEY_MISMATCH", "box_truth key combo must appear once, at correct_option", iid))
            continue
        if (m["decisive"] or 0) < 2:
            findings.append(fail("COMBO_DECIDED_TOO_EARLY", f"answer fixed after judging {m['decisive']} statement", iid))
        for s in N_GATE.LETTERS[:len(truth)]:
            left = sum(1 for c in combos if (s in c) == (s in key))
            if left < 2:
                findings.append(fail("SINGLE_STATEMENT_COLLAPSE", f"judging {s} alone leaves {left} option", iid))
                break
    # 20-5 KOR negative stems
    pol = [str(it.get("stem_polarity", "")).upper() for it in rows if it.get("stem_polarity")]
    if subject == "KOR" and len(pol) >= 10:
        checked = True
        lo, hi = N_GATE.KOR_NEG_STEM_BAND
        neg = pol.count("NEGATIVE")
        if not lo * len(pol) - 1 <= neg <= hi * len(pol) + 1:
            findings.append(fail("KOR_NEG_STEM_OUT_OF_BAND", f"negative stems {neg}/{len(pol)} outside {lo:.0%}-{hi:.0%}"))
    # 20-6 hidden identity
    hid = [bool(it.get("hidden_mapping")) for it in rows if "hidden_mapping" in it]
    if subject in {"SCI", "SOC", "HIS"} and len(hid) >= 10:
        checked = True
        if sum(hid) / len(hid) < N_GATE.HIDDEN_MAPPING_MIN_SHARE:
            findings.append(fail("HIDDEN_MAPPING_SHORT", f"only {sum(hid)}/{len(hid)} items hide the identity"))
    # 20-7 ENG school-only formats (warning)
    if subject == "ENG" and len(rows) >= 10:
        checked = True
        if not any(str(it.get("school_format", "")).upper() in N_GATE.ENG_SCHOOL_FORMATS for it in rows):
            warnings.append(warn("ENG_SCHOOL_FORMAT_SHORT", f"no school-only format among {sorted(N_GATE.ENG_SCHOOL_FORMATS)}"))
    if not checked:
        return "NOT_CHECKED"
    return "FAIL" if any(f["code"] in SCHOOL_CODES for f in findings[before:]) else "PASS"


def load_payload(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    data = json.loads(text) if path.suffix.lower() == ".json" else yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError("FINAL quality profile must be a mapping")
    return data


def fail(code: str, message: str, item_id: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"severity": "FAIL", "code": code, "message": message}
    if item_id:
        out["item_id"] = item_id
    return out


def warn(code: str, message: str) -> dict[str, Any]:
    return {"severity": "WARN", "code": code, "message": message}


def _points_ok(value: Any) -> bool:
    try:
        return abs(round(float(value) * 10) - float(value) * 10) < 1e-6 and float(value) > 0
    except (TypeError, ValueError):
        return False


def check_v12(data: dict[str, Any], items: list[Any], findings: list[dict[str, Any]], warnings: list[dict[str, Any]]) -> dict[str, str]:
    """§13-§17: blueprint, points, time budget, constructed response, judgment axis, answer position."""
    rows = [it for it in items if isinstance(it, dict)]
    blueprint = data.get("exam_blueprint")
    constructed = [c for c in (data.get("constructed") or []) if isinstance(c, dict)]
    status: dict[str, str] = {}
    before = len(findings)

    if not isinstance(blueprint, dict):
        warnings.append(warn("V12_PROFILE_INCOMPLETE", "exam_blueprint missing: blueprint/points/constructed-response not checked"))
        for key in ("BLUEPRINT_FIDELITY", "POINTS_DESIGN", "CONSTRUCTED_RESPONSE", "TIME_BUDGET"):
            status[key] = "NOT_CHECKED"
    else:
        sel = blueprint.get("selected") or {}
        ess = blueprint.get("essay") or {}
        if int(sel.get("items", -1)) != len(rows):
            findings.append(fail("BLUEPRINT_SELECTED_COUNT_MISMATCH", f"selected items {len(rows)} != notice {sel.get('items')}"))
        if int(ess.get("items", 0) or 0) != len(constructed):
            findings.append(fail("BLUEPRINT_ESSAY_COUNT_MISMATCH", f"essay items {len(constructed)} != notice {ess.get('items')}"))
        for part, want in (blueprint.get("parts") or {}).items():
            got_sel = sum(1 for it in rows if str(it.get("part", "")) == str(part))
            got_ess = sum(1 for it in constructed if str(it.get("part", "")) == str(part))
            if got_sel != int(want.get("selected", 0) or 0) or got_ess != int(want.get("essay", 0) or 0):
                findings.append(fail("BLUEPRINT_PART_MISMATCH", f"part {part}: {got_sel}+{got_ess} != {want.get('selected', 0)}+{want.get('essay', 0)}"))

        # §14 points
        pts = [it.get("points") for it in rows]
        if any(p is None for p in pts):
            findings.append(fail("POINTS_MISSING", "every selected item needs points"))
        else:
            if any(not _points_ok(p) for p in pts) or any(not _points_ok(c.get("points")) for c in constructed):
                findings.append(fail("POINTS_STEP_INVALID", "points must be positive multiples of 0.1"))
            total = round(sum(float(p) for p in pts), 2)
            if "points" in sel and abs(total - float(sel["points"])) > 0.01:
                findings.append(fail("POINTS_SUM_MISMATCH", f"selected points {total} != notice {sel['points']}"))
            low = [float(it["points"]) for it in rows if str(it.get("actual_difficulty", "")).upper() in {"D1", "D2"}]
            high = [float(it["points"]) for it in rows if str(it.get("actual_difficulty", "")).upper() in {"D4", "D5"}]
            if low and high and max(low) > min(high):
                findings.append(fail("POINTS_DIFFICULTY_INVERSION", f"max D1-D2 points {max(low)} > min D4-D5 points {min(high)}"))
            if len(set(float(p) for p in pts)) == 1 and not blueprint.get("points_fixed_by_type_library"):
                warnings.append(warn("POINTS_FLAT", "all selected items carry the same points"))
        if constructed and "points" in ess:
            c_total = round(sum(float(c.get("points", 0) or 0) for c in constructed), 2)
            if abs(c_total - float(ess["points"])) > 0.01:
                findings.append(fail("POINTS_SUM_MISMATCH", f"essay points {c_total} != notice {ess['points']}"))

        # §16 constructed response
        for c in constructed:
            cid = str(c.get("item_id", "CRQ"))
            missing = [f for f in CRQ_REQUIRED if c.get(f) in (None, "")]
            if missing:
                findings.append(fail("CRQ_FIELD_MISSING", f"missing: {', '.join(missing)}", cid))
                continue
            elements = c.get("scoring_elements")
            if not isinstance(elements, list) or not elements or not all(isinstance(e, dict) for e in elements):
                findings.append(fail("CRQ_FIELD_MISSING", "scoring_elements must be a non-empty list of mappings", cid))
                continue
            e_total = round(sum(float(e.get("points", 0) or 0) for e in elements), 2)
            if abs(e_total - float(c["points"])) > 0.01:
                findings.append(fail("CRQ_ELEMENT_POINTS_MISMATCH", f"elements {e_total} != points {c['points']}", cid))
            if float(c["points"]) >= 4 and len(elements) < 2:
                findings.append(fail("CRQ_SCORING_ELEMENTS_SHORT", "points>=4 requires >=2 scoring elements", cid))
            for e in elements:
                text = str(e.get("element", "")).strip()
                if not text or any(w in text for w in UNOBSERVABLE_WORDS):
                    findings.append(fail("CRQ_ELEMENT_UNOBSERVABLE", f"element not observable in an answer: {text!r}", cid))

        # §15 time budget
        minutes = blueprint.get("exam_minutes")
        if not minutes:
            warnings.append(warn("TIME_BUDGET_UNCHECKED", "exam_minutes not provided; time budget not checked"))
            status["TIME_BUDGET"] = "UNCHECKED"
        else:
            est = sum(TIME_MINUTES["MCQ"].get(str(it.get("expected_time_class", "")).upper(), 2.0) for it in rows)
            est += sum(TIME_MINUTES["CR"].get(str(c.get("expected_time_class", "STANDARD")).upper(), 3.5) for c in constructed)
            if est > float(minutes) * 0.90:
                findings.append(fail("TIME_BUDGET_OVER", f"estimated {est:.1f} min > 90% of {minutes} min"))
            elif est < float(minutes) * 0.60:
                findings.append(fail("TIME_BUDGET_UNDER", f"estimated {est:.1f} min < 60% of {minutes} min"))
            status["TIME_BUDGET_ESTIMATE_MIN"] = f"{est:.1f}"

        # §17 answer position
        keys = [int(it.get("correct_option", 0) or 0) for it in rows]
        if len(keys) >= 10:
            empty = [k for k in range(1, 6) if k not in keys]
            if empty:
                findings.append(fail("ANSWER_POSITION_ZERO_SLOT", f"answer positions never used: {empty}"))
            run = 1
            for a, b in zip(keys, keys[1:]):
                run = run + 1 if a == b else 1
                if run >= 3:
                    findings.append(fail("ANSWER_POSITION_RUN", "same answer position three times in a row"))
                    break

    # §17 judgment axis (checked whenever present; required with a blueprint)
    axes = [str(it.get("judgment_axis", "")).strip() for it in rows]
    if any(axes) or isinstance(blueprint, dict):
        if not all(axes):
            findings.append(fail("JUDGMENT_AXIS_MISSING", "every selected item needs judgment_axis"))
        for axis, count in Counter(a for a in axes if a).items():
            if count >= 3:
                findings.append(fail("JUDGMENT_AXIS_REPEAT", f"judgment axis {axis!r} used {count}x"))
    else:
        status["JUDGMENT_AXIS"] = "NOT_CHECKED"

    new = findings[before:]
    for key, codes in V12_CODES.items():
        if key in status and status[key] in {"NOT_CHECKED", "UNCHECKED"}:
            continue
        status[key] = "FAIL" if any(f["code"] in codes for f in new) else "PASS"
    return status


def analyze_rounds(payloads: list[dict[str, Any]]) -> dict[str, Any]:
    """§18: parity between FINAL rounds (1회, 2회, ...). Each round must also pass analyze() on its own."""
    findings: list[dict[str, Any]] = []
    per_round = [analyze(p) for p in payloads]
    stats = []
    for p in payloads:
        rows = [it for it in p.get("items", []) if isinstance(it, dict)]
        n = max(1, len(rows))
        levels = [int(str(it.get("actual_difficulty", "D0"))[1]) for it in rows if str(it.get("actual_difficulty", "")).upper() in DIFFICULTIES]
        stats.append({
            "mean": sum(levels) / n,
            "d45": sum(1 for v in levels if v >= 4) / n,
            "axes": {str(it.get("judgment_axis", "")).strip() for it in rows if str(it.get("judgment_axis", "")).strip()},
            "pairs": {(str(it.get("passage_id", "")), str(it.get("question_task_form", ""))) for it in rows if it.get("passage_id")},
        })
    ascending = any(str(p.get("round_progression", "")).upper() == "ASCENDING" for p in payloads)
    for i in range(len(stats)):
        for j in range(i + 1, len(stats)):
            a, b = stats[i], stats[j]
            tag = f"round{i + 1}-round{j + 1}"
            if not ascending and abs(a["mean"] - b["mean"]) > 0.15:
                findings.append(fail("ROUND_MEAN_LEVEL_GAP", f"{tag}: mean {a['mean']:.2f} vs {b['mean']:.2f}"))
            if not ascending and abs(a["d45"] - b["d45"]) > 0.10:
                findings.append(fail("ROUND_D45_GAP", f"{tag}: D4+D5 {a['d45']:.2f} vs {b['d45']:.2f}"))
            base = min(len(a["axes"]), len(b["axes"]))
            if base and len(a["axes"] & b["axes"]) / base > 0.30:
                findings.append(fail("ROUND_AXIS_OVERLAP", f"{tag}: {len(a['axes'] & b['axes'])}/{base} judgment axes shared"))
            reused = a["pairs"] & b["pairs"]
            if reused:
                findings.append(fail("ROUND_ITEM_REUSE", f"{tag}: passage+task reused {sorted(reused)[:3]}"))
    blocked = [i + 1 for i, r in enumerate(per_round) if r["status"] != "PASS"]
    if blocked:
        findings.append(fail("ROUND_INDIVIDUAL_FAIL", f"rounds failing the single-round gate: {blocked}"))
    return {
        "tool": "ARC_FINAL_ROUND_PARITY_V1.2_EXEC",
        "status": "FAIL" if findings else "PASS",
        "round_count": len(payloads),
        "ROUND_PARITY": "FAIL" if findings else "PASS",
        "rounds": [{"status": r["status"], "FINAL_RELEASE": r["FINAL_RELEASE"]} for r in per_round],
        "findings": findings,
    }


def analyze(data: dict[str, Any]) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    if str(data.get("product_mode", "")).upper() != "ARC_FINAL":
        findings.append(fail("PRODUCT_MODE_INVALID", "product_mode must be ARC_FINAL"))

    items = data.get("items")
    item_count = data.get("item_count")
    if not isinstance(items, list) or not isinstance(item_count, int) or item_count != len(items):
        findings.append(fail("ITEM_COUNT_MISMATCH", "item_count must equal len(items)"))
        items = items if isinstance(items, list) else []
        item_count = len(items)

    difficulty_counts = {level: 0 for level in sorted(DIFFICULTIES)}
    longest_key = 0
    long_run = 0
    max_long_run = 0

    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            findings.append(fail("ITEM_INVALID", "each item must be a mapping"))
            continue
        item_id = str(item.get("item_id", "")).strip() or f"ITEM-{index}"
        difficulty = str(item.get("actual_difficulty", "")).upper()
        if difficulty not in DIFFICULTIES:
            findings.append(fail("DIFFICULTY_INVALID", "actual_difficulty must be D1-D5", item_id))
        else:
            difficulty_counts[difficulty] += 1

        strong = item.get("strong_distractor_count")
        effective = item.get("effective_choice_count")
        plausible = item.get("first_pass_plausible_candidates")
        reasoning = item.get("reasoning_steps")
        immediate = item.get("immediate_elimination_count")
        evidence_count = item.get("evidence_count", 1)

        for field, value in (
            ("strong_distractor_count", strong),
            ("effective_choice_count", effective),
            ("first_pass_plausible_candidates", plausible),
            ("reasoning_steps", reasoning),
            ("immediate_elimination_count", immediate),
            ("evidence_count", evidence_count),
        ):
            if not isinstance(value, int) or value < 0:
                findings.append(fail("METRIC_INVALID", f"{field} must be non-negative int", item_id))

        if difficulty in {"D3", "D4", "D5"}:
            if isinstance(strong, int) and strong < 2:
                findings.append(fail("WEAK_DISTRACTOR_HARD_FAIL", "D3+ requires >=2 strong distractors", item_id))
            if isinstance(plausible, int) and plausible < 3:
                findings.append(fail("OBVIOUS_KEY_HARD_FAIL", "D3+ requires >=3 first-pass plausible candidates", item_id))
        if difficulty in {"D4", "D5"} and isinstance(effective, int) and effective < 4:
            findings.append(fail("EFFECTIVE_CHOICE_COUNT_LOW", "D4/D5 requires effective_choice_count >=4", item_id))
        if difficulty == "D4" and isinstance(reasoning, int) and reasoning < 2:
            findings.append(fail("FAKE_D4", "D4 requires at least two reasoning steps", item_id))
        if difficulty == "D5":
            if isinstance(reasoning, int) and reasoning < 3:
                findings.append(fail("FAKE_D5", "D5 requires at least three reasoning steps", item_id))
            if isinstance(evidence_count, int) and evidence_count < 2:
                findings.append(fail("D5_EVIDENCE_SHORT", "D5 requires evidence_count >=2", item_id))
            if isinstance(immediate, int) and immediate > 1:
                findings.append(fail("D5_TOO_MANY_IMMEDIATE_ELIMINATIONS", "D5 requires <=1 immediate elimination", item_id))

        second_best = int(item.get("second_best_option", 0) or 0)
        correct = int(item.get("correct_option", 0) or 0)
        if second_best not in range(1, 6) or correct not in range(1, 6) or second_best == correct:
            findings.append(fail("SECOND_BEST_INVALID", "correct/second_best must be distinct options 1-5", item_id))
        if not str(item.get("second_best_refutation", "")).strip():
            findings.append(fail("SECOND_BEST_REFUTATION_MISSING", "second_best_refutation is required", item_id))

        lengths = item.get("option_lengths_chars")
        if not isinstance(lengths, list) or len(lengths) != 5 or not all(isinstance(v, int) and v > 0 for v in lengths):
            findings.append(fail("OPTION_LENGTHS_INVALID", "option_lengths_chars must be five positive ints", item_id))
        elif correct in range(1, 6):
            c_len = lengths[correct - 1]
            maximum = max(lengths)
            median = float(statistics.median(lengths))
            unique_longest = c_len == maximum and lengths.count(maximum) == 1
            if unique_longest:
                longest_key += 1
            ratio = c_len / median if median else 999.0
            justified = item.get("length_justified") is True
            detail_outlier = item.get("correct_detail_outlier") is True
            if unique_longest and ratio >= 1.25 and not justified:
                findings.append(fail("CORRECT_OPTION_LENGTH_BIAS", f"unique longest correct option ratio={ratio:.2f}", item_id))
            if detail_outlier and not justified:
                findings.append(fail("CORRECT_DETAIL_OUTLIER", "correct option is uniquely more detailed without structural need", item_id))

        school_relative = str(item.get("school_relative", "")).upper()
        if school_relative == "BELOW_SCHOOL":
            findings.append(fail("BELOW_SCHOOL_FINAL_ITEM", "FINAL may not include unjustified BELOW_SCHOOL items", item_id))

        time_class = str(item.get("expected_time_class", "")).upper()
        if time_class not in TIME_CLASSES:
            findings.append(fail("EXPECTED_TIME_CLASS_INVALID", "expected_time_class must be SHORT/STANDARD/LONG", item_id))
        if time_class == "LONG":
            long_run += 1
            max_long_run = max(max_long_run, long_run)
        else:
            long_run = 0

    n = max(1, item_count)
    d12 = difficulty_counts["D1"] + difficulty_counts["D2"]
    d45 = difficulty_counts["D4"] + difficulty_counts["D5"]
    d12_rate = d12 / n
    d45_rate = d45 / n
    longest_rate = longest_key / n

    anchor = data.get("difficulty_anchor")
    anchor_required = data.get("difficulty_anchor_required") is True
    mean_level = sum(int(k[1]) * v for k, v in difficulty_counts.items()) / n
    anchor_view = None
    if item_count >= 10 and isinstance(anchor, dict):
        mode = str(anchor.get("mode", "")).upper()
        source_exam_count = int(anchor.get("source_exam_count", 0) or 0)
        corpus = str(anchor.get("corpus", "")).strip()
        if mode in {"MULTI_EXAM_ENSEMBLE", "DIRECT_SCOPE_PLUS_MULTI_EXAM"}:
            if source_exam_count < 2 or not corpus:
                findings.append(fail(
                    "FINAL_ANCHOR_PROVENANCE_INVALID",
                    f"multi-exam anchor requires source_exam_count>=2 and corpus; got count={source_exam_count}, corpus={bool(corpus)}",
                ))
        prof, tol = anchor["profile"], anchor["tolerance"]
        d3_rate = difficulty_counts["D3"] / n
        for name, got in (("D12", d12_rate), ("D3", d3_rate), ("D45", d45_rate)):
            want = float(prof["shares"][name])
            if abs(got - want) > float(tol["share"]):
                easier = (name == "D45" and got < want) or (name == "D12" and got > want)
                code = "FINAL_SCHOOL_ANCHOR_EASIER" if easier else "FINAL_SCHOOL_ANCHOR_SHARE_OFF"
                findings.append(fail(code, f"{name} share {got:.2f} vs anchor {want:.2f} (±{float(tol['share']):.2f})"))
        if abs(mean_level - float(prof["mean_level"])) > float(tol["mean_level"]):
            code = "FINAL_SCHOOL_ANCHOR_EASIER" if mean_level < float(prof["mean_level"]) else "FINAL_SCHOOL_ANCHOR_HARDER"
            findings.append(fail(code, f"mean level {mean_level:.2f} vs anchor {float(prof['mean_level']):.2f} (±{float(tol['mean_level']):.2f})"))
        if longest_rate > 0.30:
            findings.append(fail("LONGEST_OPTION_IS_KEY_RATE", f"rate {longest_rate:.2f} exceeds 0.30"))
        late_start = math.floor(item_count * 0.70)
        late_d4_plus = sum(1 for item in items[late_start:] if isinstance(item, dict) and str(item.get("actual_difficulty", "")).upper() in {"D4", "D5"})
        late_required = int(tol.get("late_section_d45_min", 1))
        if late_d4_plus < late_required:
            findings.append(fail("LATE_SECTION_DISCRIMINATION_SHORT", f"late D4+ {late_d4_plus} < {late_required}"))
        anchor_view = {
            "anchor_id": anchor.get("anchor_id"),
            "mode": mode or "LEGACY_SINGLE_EXAM",
            "source_exam_count": source_exam_count,
            "corpus": corpus or None,
            "confidence": anchor.get("confidence"),
            "anchor_shares": prof["shares"],
            "anchor_mean_level": prof["mean_level"],
            "D3_RATE": round(d3_rate, 4),
            "MEAN_LEVEL": round(mean_level, 2),
        }
    elif item_count >= 10 and anchor_required:
        findings.append(fail("FINAL_SCHOOL_ANCHOR_MISSING", "FINAL requires a subject-specific Dongbuk multi-exam difficulty anchor"))
        late_d4_plus = None
    elif item_count >= 10:
        if d12_rate > 0.25:
            findings.append(fail("FINAL_TOO_EASY_DISTRIBUTION", f"D1+D2 rate {d12_rate:.2f} exceeds 0.25"))
        if d45_rate < 0.30:
            findings.append(fail("FINAL_HIGH_DIFFICULTY_FLOOR_MISSED", f"D4+D5 rate {d45_rate:.2f} below 0.30"))
        if longest_rate > 0.30:
            findings.append(fail("LONGEST_OPTION_IS_KEY_RATE", f"rate {longest_rate:.2f} exceeds 0.30"))

        late_start = math.floor(item_count * 0.70)
        late_items = items[late_start:]
        late_d4_plus = sum(1 for item in late_items if isinstance(item, dict) and str(item.get("actual_difficulty", "")).upper() in {"D4", "D5"})
        late_required = 2 if item_count >= 20 else 1
        if late_d4_plus < late_required:
            findings.append(fail("LATE_SECTION_DISCRIMINATION_SHORT", f"late D4+ {late_d4_plus} < {late_required}"))
    else:
        late_d4_plus = None

    if max_long_run >= 3:
        findings.append(fail("TIME_PRESSURE_LONG_RUN", "three or more LONG items are consecutive"))

    warnings: list[dict[str, Any]] = []
    v12_status = check_v12(data, items, findings, warnings)
    school_status = check_school(data, items, findings, warnings)

    status = "FAIL" if findings else "PASS"
    return {
        "tool": "ARC_FINAL_QUALITY_GATE_V1.2_EXEC",
        "status": status,
        "item_count": item_count,
        "fail_count": len(findings),
        "difficulty_profile": {
            **difficulty_counts,
            "D1_D2_RATE": round(d12_rate, 4),
            "D4_D5_RATE": round(d45_rate, 4),
            "LATE_SECTION_D4_PLUS": late_d4_plus,
            "MODE": "SCHOOL_MULTI_EXAM_ANCHOR" if anchor_view and anchor_view.get("mode") in {"MULTI_EXAM_ENSEMBLE", "DIRECT_SCOPE_PLUS_MULTI_EXAM"} else ("SCHOOL_ANCHOR" if anchor_view else "FIXED_PROFILE"),
            **({"SCHOOL_ANCHOR": anchor_view} if anchor_view else {}),
        },
        "item_quality_profile": {
            "LONGEST_OPTION_IS_KEY_RATE": round(longest_rate, 4),
            "MAX_CONSECUTIVE_LONG_ITEMS": max_long_run,
        },
        "FINAL_DIFFICULTY": "PASS" if not any(f["code"] in {"FINAL_SCHOOL_ANCHOR_EASIER", "FINAL_SCHOOL_ANCHOR_HARDER", "FINAL_SCHOOL_ANCHOR_SHARE_OFF", "FINAL_SCHOOL_ANCHOR_MISSING", "FINAL_ANCHOR_PROVENANCE_INVALID", "FINAL_TOO_EASY_DISTRIBUTION", "FINAL_HIGH_DIFFICULTY_FLOOR_MISSED", "LATE_SECTION_DISCRIMINATION_SHORT", "FAKE_D4", "FAKE_D5", "D5_EVIDENCE_SHORT"} for f in findings) else "FAIL",
        "FINAL_ITEM_QUALITY": "PASS" if not any(f["code"] in {"WEAK_DISTRACTOR_HARD_FAIL", "OBVIOUS_KEY_HARD_FAIL", "EFFECTIVE_CHOICE_COUNT_LOW", "CORRECT_OPTION_LENGTH_BIAS", "CORRECT_DETAIL_OUTLIER", "LONGEST_OPTION_IS_KEY_RATE", "SECOND_BEST_INVALID", "SECOND_BEST_REFUTATION_MISSING"} for f in findings) else "FAIL",
        **v12_status,
        "SCHOOL_PATTERNS": school_status,
        "FINAL_RELEASE": "PASS" if status == "PASS" else "BLOCKED",
        "findings": findings,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("profile", type=Path)
    ap.add_argument("--rounds", type=Path, nargs="*", default=[], help="other FINAL rounds for §18 parity")
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    if args.rounds:
        result = analyze_rounds([load_payload(p) for p in [args.profile, *args.rounds]])
    else:
        result = analyze(load_payload(args.profile))
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
