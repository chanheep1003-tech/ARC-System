#!/usr/bin/env python3
"""Behavioral smoke for ARC FINAL quality gate."""
from __future__ import annotations
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("final_quality_gate", ROOT / "tooling/final/final_quality_gate.py")
mod = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(mod)

def item(i, d, correct=2, lengths=None):
    return {
        "item_id": f"F-{i:03d}",
        "actual_difficulty": d,
        "reasoning_steps": 3 if d == "D5" else (2 if d in {"D3", "D4"} else 1),
        "evidence_count": 2 if d == "D5" else 1,
        "strong_distractor_count": 2,
        "effective_choice_count": 5 if d in {"D4", "D5"} else 4,
        "first_pass_plausible_candidates": 3,
        "immediate_elimination_count": 1 if d == "D5" else 2,
        "correct_option": correct,
        "second_best_option": 3 if correct != 3 else 4,
        "second_best_refutation": "Fails one limiting condition.",
        "option_lengths_chars": lengths or [32, 34, 31, 35, 33],
        "correct_detail_outlier": False,
        "length_justified": False,
        "school_relative": "ABOVE_SCHOOL" if d == "D5" else ("SCHOOL_UPPER" if d == "D4" else "SCHOOL_STANDARD"),
        "expected_time_class": "LONG" if d == "D5" else "STANDARD",
    }

diffs=["D2","D3","D3","D3","D3","D3","D4","D4","D4","D5"]
good={"product_mode":"ARC_FINAL","item_count":10,"items":[item(i+1,d) for i,d in enumerate(diffs)]}
assert mod.analyze(good)["status"] == "PASS"

multi_anchor = {
    "anchor_id": "TEST_MULTI_EXAM",
    "mode": "MULTI_EXAM_ENSEMBLE",
    "source_exam_count": 4,
    "corpus": "quality/anchors/DONGBUK_ACTUAL_EXAM_DIFFICULTY_CORPUS_V1.0.yaml",
    "confidence": "HIGH",
    "profile": {
        "shares": {"D12": 0.10, "D3": 0.50, "D45": 0.40},
        "mean_level": 3.40,
    },
    "tolerance": {"share": 0.001, "mean_level": 0.01, "late_section_d45_min": 1},
}
anchored = dict(good)
anchored["difficulty_anchor_required"] = True
anchored["difficulty_anchor"] = multi_anchor
assert mod.analyze(anchored)["status"] == "PASS"
assert mod.analyze(anchored)["difficulty_profile"]["MODE"] == "SCHOOL_MULTI_EXAM_ANCHOR"

missing = dict(good)
missing["difficulty_anchor_required"] = True
assert "FINAL_SCHOOL_ANCHOR_MISSING" in {x["code"] for x in mod.analyze(missing)["findings"]}

bad_provenance = dict(anchored)
bad_provenance["difficulty_anchor"] = dict(multi_anchor)
bad_provenance["difficulty_anchor"]["source_exam_count"] = 1
assert "FINAL_ANCHOR_PROVENANCE_INVALID" in {x["code"] for x in mod.analyze(bad_provenance)["findings"]}

weak={"product_mode":"ARC_FINAL","item_count":10,"items":[dict(x) for x in good["items"]]}
weak["items"][2]["strong_distractor_count"]=0
assert "WEAK_DISTRACTOR_HARD_FAIL" in {x["code"] for x in mod.analyze(weak)["findings"]}

length={"product_mode":"ARC_FINAL","item_count":10,"items":[dict(x) for x in good["items"]]}
length["items"][1]["correct_option"]=5
length["items"][1]["option_lengths_chars"]=[20,21,19,22,40]
assert "CORRECT_OPTION_LENGTH_BIAS" in {x["code"] for x in mod.analyze(length)["findings"]}

fake={"product_mode":"ARC_FINAL","item_count":10,"items":[dict(x) for x in good["items"]]}
fake["items"][7]["reasoning_steps"]=1
assert "FAKE_D4" in {x["code"] for x in mod.analyze(fake)["findings"]}

easy={"product_mode":"ARC_FINAL","item_count":10,"items":[item(i+1,"D2") for i in range(10)]}
codes={x["code"] for x in mod.analyze(easy)["findings"]}
assert "FINAL_TOO_EASY_DISTRIBUTION" in codes
assert "FINAL_HIGH_DIFFICULTY_FLOOR_MISSED" in codes

# ---- V1.2: blueprint / points / time / constructed response / judgment axis / rounds
import copy
assert "V12_PROFILE_INCOMPLETE" in {w["code"] for w in mod.analyze(good)["warnings"]}
POINTS = {"D2": 2.5, "D3": 3.0, "D4": 3.5, "D5": 4.0}
KEYS = [1, 2, 3, 4, 5, 2, 3, 1, 5, 4]
v12 = {"product_mode": "ARC_FINAL", "item_count": 10, "items": [],
       "exam_blueprint": {"selected": {"items": 10, "points": 32.0}, "essay": {"items": 1, "points": 5},
                          "parts": {"A": {"selected": 5, "essay": 1}, "B": {"selected": 5, "essay": 0}},
                          "exam_minutes": 30},
       "constructed": [{"item_id": "S-1", "part": "A", "points": 5, "conditions": "1) 40자 이내 2) '전자' 포함",
                        "model_answer": "...", "partial_credit": "요소별", "deductions": "조건 위반 1점",
                        "accepted_variants": ["..."], "expected_time_class": "STANDARD",
                        "scoring_elements": [{"element": "'전자'를 쓴다", "points": 2},
                                             {"element": "이동 방향을 쓴다", "points": 3}]}]}
for i, d in enumerate(diffs):
    row = item(i + 1, d, correct=KEYS[i])
    row.update(points=POINTS[d], judgment_axis=f"axis-{i}", part="A" if i < 5 else "B",
               passage_id=f"P{i}", question_task_form="CASE_APPLICATION")
    v12["items"].append(row)
r = mod.analyze(v12)
assert r["status"] == "PASS", r["findings"]
for key in ("BLUEPRINT_FIDELITY", "POINTS_DESIGN", "TIME_BUDGET", "CONSTRUCTED_RESPONSE", "JUDGMENT_AXIS"):
    assert r[key] == "PASS", (key, r[key])

def v12_codes(mutate):
    x = copy.deepcopy(v12); mutate(x)
    return {f["code"] for f in mod.analyze(x)["findings"]}

assert "BLUEPRINT_SELECTED_COUNT_MISMATCH" in v12_codes(lambda x: x["exam_blueprint"]["selected"].update(items=12))
assert "BLUEPRINT_PART_MISMATCH" in v12_codes(lambda x: x["items"][0].update(part="B"))
assert "POINTS_SUM_MISMATCH" in v12_codes(lambda x: x["items"][0].update(points=3.0))
assert "POINTS_DIFFICULTY_INVERSION" in v12_codes(lambda x: x["items"][0].update(points=3.6))
assert "POINTS_STEP_INVALID" in v12_codes(lambda x: x["items"][0].update(points=2.55))
assert "TIME_BUDGET_OVER" in v12_codes(lambda x: x["exam_blueprint"].update(exam_minutes=20))
assert "TIME_BUDGET_UNDER" in v12_codes(lambda x: x["exam_blueprint"].update(exam_minutes=60))
assert "CRQ_ELEMENT_POINTS_MISMATCH" in v12_codes(lambda x: x["constructed"][0]["scoring_elements"].pop())
assert "CRQ_FIELD_MISSING" in v12_codes(lambda x: x["constructed"][0].pop("deductions"))
assert "CRQ_ELEMENT_UNOBSERVABLE" in v12_codes(lambda x: x["constructed"][0]["scoring_elements"][0].update(element="적절히 서술했는가"))
assert "JUDGMENT_AXIS_REPEAT" in v12_codes(lambda x: [x["items"][k].update(judgment_axis="same") for k in (1, 3, 5)])
assert "ANSWER_POSITION_RUN" in v12_codes(lambda x: [x["items"][k].update(correct_option=2, second_best_option=3) for k in (0, 1, 2)])
assert "ANSWER_POSITION_ZERO_SLOT" in v12_codes(lambda x: [x["items"][k].update(correct_option=1) for k in (4, 8)])
no_time = copy.deepcopy(v12); no_time["exam_blueprint"].pop("exam_minutes")
assert mod.analyze(no_time)["TIME_BUDGET"] == "UNCHECKED"

# rounds
r2 = copy.deepcopy(v12)
for k, row in enumerate(r2["items"]):
    row.update(judgment_axis=f"axis-r2-{k}", passage_id=f"Q{k}")
assert mod.analyze_rounds([v12, r2])["status"] == "PASS"
same = copy.deepcopy(v12)
assert {"ROUND_AXIS_OVERLAP", "ROUND_ITEM_REUSE"} <= {f["code"] for f in mod.analyze_rounds([v12, same])["findings"]}
harder = copy.deepcopy(r2)
for k in (1, 2, 3):
    harder["items"][k].update(actual_difficulty="D4", points=3.5, reasoning_steps=2, effective_choice_count=5)
assert "ROUND_D45_GAP" in {f["code"] for f in mod.analyze_rounds([v12, harder])["findings"]}

# §20 (2026-12-04) hard-school 내신 patterns
assert r["SCHOOL_PATTERNS"] == "PASS", r["SCHOOL_PATTERNS"]  # v12 fixture has decimal points; top items are D4+
assert mod.analyze(good)["SCHOOL_PATTERNS"] == "NOT_CHECKED"
top_easy = copy.deepcopy(v12)
low_id = next(k for k, row in enumerate(top_easy["items"]) if row["actual_difficulty"] in {"D1", "D2"})
top_easy["items"][low_id]["points"] = 9.9
assert "POINTS_TOP_NOT_HARD" in {f["code"] for f in mod.analyze(top_easy)["findings"]}
box = copy.deepcopy(v12)
box["items"][0].update(box_truth=[True, False, True], option_combos=["ㄱ", "ㄷ", "ㄱ,ㄴ", "ㄴ,ㄷ", "ㄱ,ㄴ,ㄷ"],
                       correct_option=1)
assert "SINGLE_STATEMENT_COLLAPSE" not in {f["code"] for f in mod.analyze(box)["findings"]}
box["items"][0].update(option_combos=["ㄱ,ㄷ", "ㄱ,ㄹ", "ㄴ,ㄹ", "ㄱ,ㄷ,ㄹ", "ㄴ,ㄷ,ㄹ"], box_truth=[True, False, True, False])
assert "SINGLE_STATEMENT_COLLAPSE" in {f["code"] for f in mod.analyze(box)["findings"]}  # 은광여고 2021 13번 shape
his = copy.deepcopy(v12); his["subject"] = "HIS"
for row in his["items"]:
    row["hidden_mapping"] = False
    if row["actual_difficulty"] == "D5":
        row["complexity_features"] = ["HIDDEN_KNOWLEDGE", "UNSEEN_CASE"]
his_codes = {f["code"] for f in mod.analyze(his)["findings"]}
assert {"HIDDEN_MAPPING_SHORT", "SCHOOL_TOP_ITEM_PLAIN"} <= his_codes, his_codes
print("ARC FINAL QUALITY GATE SMOKE: PASS")
