#!/usr/bin/env python3
"""Behavioral smoke + fault injection for ARC N balance gate V1.1."""
from __future__ import annotations

import copy
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("n_balance_gate", ROOT / "tooling/n/n_balance_gate.py")
mod = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(mod)

FORMS = ["SINGLE_BEST_STATEMENT", "CASE_APPLICATION", "COMPARISON_MATRIX", "DATA_INFERENCE", "ERROR_CORRECTION"]
AXES = ["axis-A", "axis-B", "axis-C", "axis-D", "axis-E"]
# 20 MCQ, STANDARD level: D1 1, D2 6, D3 8, D4 4, D5 1; advanced 5 (25%), mostly in back half.
DIFFS = ["D2", "D1", "D2", "D3", "D2", "D3", "D3", "D2", "D4", "D3",
         "D3", "D2", "D4", "D3", "D2", "D3", "D4", "D3", "D5", "D4"]
ADV_SLOTS = {8, 12, 16, 18, 19}


def mcq(i: int) -> dict:
    layer = "ADVANCED_DISCRIMINATION" if i in ADV_SLOTS else "CORE_EXAM_POINT"
    axis = AXES[i % 5]
    return {
        "item_id": f"N-{i + 1:03d}", "format": "MCQ", "arc_n_layer": layer,
        "core_exam_axis": axis, "core_exam_evidence": "학습지 p.3",
        "advanced_reasoning_mechanism": "복수 조건 통합" if layer.startswith("ADV") else "",
        "advanced_base_axis": axis if layer.startswith("ADV") else "",
        "question_task_form": FORMS[(i // 5 + i) % 5], "actual_difficulty": DIFFS[i],
    }


CR = {"item_id": "N-CR1", "format": "CR", "points": 5, "conditions": "40자 이내, '예사소리' 포함",
      "model_answer": "...", "partial_credit": "요소별 부분 점수",
      "scoring_elements": [{"element": "'예사소리'를 쓴다", "points": 2}, {"element": "받침 조건을 쓴다", "points": 3}]}

good = {"product_mode": "ARC_N", "subject": "SOC", "n_level": "STANDARD", "items": [mcq(i) for i in range(20)] + [CR]}
res = mod.analyze(good)
assert res["status"] == "PASS", res["findings"]
assert res["ARC_N_RELEASE"] == "PASS"


def codes(payload: dict) -> set[str]:
    return {f["code"] for f in mod.analyze(payload)["findings"]}


# Fault 1: ENG N기출 pattern — D3 monoculture (78%).
mono = copy.deepcopy(good)
for i, it in enumerate(mono["items"][:20]):
    it["actual_difficulty"] = "D3" if i < 16 else "D4"
assert "DIFFICULTY_MONOCULTURE" in codes(mono)

# Fault 2: set opens with an advanced D4 item.
opener = copy.deepcopy(good)
opener["items"][0].update(arc_n_layer="ADVANCED_DISCRIMINATION", actual_difficulty="D4",
                          advanced_reasoning_mechanism="x", advanced_base_axis="axis-A")
assert "SET_OPENS_WITH_ADVANCED" in codes(opener)

# Fault 3: same axis + same task form three times.
repeat = copy.deepcopy(good)
for idx in (0, 5, 10):
    repeat["items"][idx].update(core_exam_axis="axis-A", question_task_form="SINGLE_BEST_STATEMENT")
assert "AXIS_ANGLE_REPEAT" in codes(repeat)

# Fault 4: advanced item extends an axis no CORE item covers.
orphan = copy.deepcopy(good)
orphan["items"][19]["advanced_base_axis"] = "axis-Z"
assert "ADVANCED_ORPHAN" in codes(orphan)

# Fault 5: CR element points do not add up; unobservable element.
bad_cr = copy.deepcopy(good)
bad_cr["items"][-1]["scoring_elements"] = [{"element": "개념을 이해했는가", "points": 2}]
c = codes(bad_cr)
assert "CR_ELEMENT_POINTS_MISMATCH" in c and "CR_SCORING_ELEMENTS_SHORT" in c and "CR_ELEMENT_UNOBSERVABLE" in c

# Fault 6: three consecutive D4+.
run = copy.deepcopy(good)
for idx in (16, 17, 18):
    run["items"][idx]["actual_difficulty"] = "D4"
assert "HARD_RUN" in codes(run)

# Fault 7: advanced share too high for STANDARD, but allowed at TOP when bands fit.
heavy = copy.deepcopy(good)
for idx in (10, 14, 15):
    heavy["items"][idx].update(arc_n_layer="ADVANCED_DISCRIMINATION", advanced_reasoning_mechanism="x",
                               advanced_base_axis=heavy["items"][idx]["core_exam_axis"])
assert "ADVANCED_RATE_OUT_OF_RANGE" in codes(heavy)

# Fault 8: missing CORE evidence.
noev = copy.deepcopy(good)
noev["items"][3]["core_exam_evidence"] = ""
assert "CORE_EVIDENCE_MISSING" in codes(noev)

# KOR ignores N_LEVEL bands but keeps 70/30 and flow rules.
kor = copy.deepcopy(good)
kor["subject"] = "KOR"
kor["n_level"] = "NOT_A_LEVEL"
assert mod.analyze(kor)["status"] == "PASS"

print("ARC_N_BALANCE_GATE_V1.1 smoke: PASS (8 fault injections blocked)")
