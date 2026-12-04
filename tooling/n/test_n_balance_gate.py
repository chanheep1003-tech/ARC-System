#!/usr/bin/env python3
"""Behavioral smoke + fault injection for ARC N balance gate V1.1 (incl. §20 평가원/학평 calibration)."""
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
FEATS = {"D1": [], "D2": ["IDENTIFY_THEN_APPLY"], "D3": ["IDENTIFY_THEN_APPLY", "UNSEEN_CASE"],
         "D4": ["MULTI_SOURCE", "HIDDEN_KNOWLEDGE"], "D5": ["MULTI_SOURCE", "CONDITION_CHANGE", "HIDDEN_KNOWLEDGE", "DATA_COMPUTE"]}
DISTRACTORS = [
    {"option": 1, "error_axis": "HALF_TRUE", "attractiveness": "HIGH", "needs_scope_knowledge": True, "contradicts_stimulus_text": False},
    {"option": 2, "error_axis": "SUBJECT_SWAP", "attractiveness": "HIGH", "needs_scope_knowledge": True, "contradicts_stimulus_text": False},
    {"option": 3, "error_axis": "CONDITION_SWAP", "attractiveness": "MID", "needs_scope_knowledge": False, "contradicts_stimulus_text": False},
    {"option": 4, "error_axis": "RELATION_SWAP", "attractiveness": "MID", "needs_scope_knowledge": False, "contradicts_stimulus_text": True},
]


def mcq(i: int) -> dict:
    layer = "ADVANCED_DISCRIMINATION" if i in ADV_SLOTS else "CORE_EXAM_POINT"
    axis = AXES[i % 5]
    return {
        "item_id": f"N-{i + 1:03d}", "format": "MCQ", "arc_n_layer": layer,
        "core_exam_axis": axis, "core_exam_evidence": "학습지 p.3",
        "advanced_reasoning_mechanism": "복수 조건 통합" if layer.startswith("ADV") else "",
        "advanced_base_axis": axis if layer.startswith("ADV") else "",
        "question_task_form": FORMS[(i // 5 + i) % 5], "actual_difficulty": DIFFS[i],
        "complexity_features": FEATS[DIFFS[i]], "reasoning_steps": 3 if DIFFS[i] == "D5" else 2,
        "key_transform": "HIDDEN_KNOWLEDGE", "second_best_option": 3, "second_best_refutation": "조건 하나에서 틀림",
        "distractors": [dict(x) for x in DISTRACTORS],
        "hidden_mapping": i % 3 == 0,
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
for idx in range(0, 20, 5):
    kor["items"][idx]["stem_polarity"] = "NEGATIVE"
for idx in (2, 7, 12, 17):
    kor["items"][idx]["stem_polarity"] = "NEGATIVE"
assert mod.analyze(kor)["status"] == "PASS", mod.analyze(kor)["findings"]


# ---- §16-§17 (2026-12-04): option competitiveness + item complexity
RAWLS_PSG = ("사회 정의의 원칙은 누구도 자신의 사회적 지위, 타고난 재능, 심리적 특성, 자신이 추구하는 가치관을 알지 못하는 "
             "상태에서 선택된 것이어야 한다. 자신이 누가 될지 모르는 사람은 특정 집단에만 유리한 규칙을 고를 이유가 없다. "
             "이러한 공정한 조건에서 합의된 원칙에 따라 사회 제도가 운영된다면, 그 결과로 나타나는 분배 역시 정의롭다고 할 수 있다.")
echo = copy.deepcopy(good)  # real defect: 롤스·노직 심화30 v2, item 1 option 5
echo["items"][5].update(stimulus_text=RAWLS_PSG, key_text="공정한 조건에서 합의된 원칙에 따라 제도가 운영된다면 그 결과로 나타난 분배도 정의롭다.")
assert "KEY_ECHOES_STIMULUS" in codes(echo)
ok_key = copy.deepcopy(good)  # transformed key (item 3 option 2 style) passes
ok_key["items"][5].update(stimulus_text="모든 사람은 동등한 기본적 자유를 최대한 누려야 한다. 불평등의 계기가 되는 직책과 지위는 모든 사람에게 개방되어야 한다.",
                          key_text="직책과 지위의 개방은 최소 수혜자에게 최대 이익을 보장하는 것보다 먼저 충족되어야 한다.")
assert "KEY_ECHOES_STIMULUS" not in codes(ok_key)

clone = copy.deepcopy(good)  # real defect: item 7, four distractors on one misconception
for x in clone["items"][9]["distractors"]:
    x["error_axis"] = "DEFINITION_DRIFT"
c = codes(clone)
assert "DISTRACTOR_AXIS_CLONE" in c and "DISTRACTOR_AXIS_NARROW" in c

weak = copy.deepcopy(good)
for x in weak["items"][8]["distractors"]:  # D4 item
    x.update(attractiveness="LOW", needs_scope_knowledge=False, contradicts_stimulus_text=True)
c = codes(weak)
assert {"DISTRACTOR_ATTRACTIVENESS_SHORT", "SCOPE_KNOWLEDGE_DISTRACTOR_SHORT", "STIMULUS_CONTRADICTION_GIVEAWAY"} <= c

ident = copy.deepcopy(good)  # "누구인지 알아보고 그 사람 말 고르기" labelled D4
ident["items"][8]["complexity_features"] = ["IDENTIFY_THEN_APPLY"]
assert "IDENTIFY_ONLY_OVERRATED" in codes(ident)
fake4 = copy.deepcopy(good)
fake4["items"][8]["complexity_features"] = ["MULTI_SOURCE", "CROSS_COMPARE"]
assert "FAKE_D4_COMPLEXITY" in codes(fake4)

simple = copy.deepcopy(good)
for it in simple["items"][:20]:
    it["question_task_form"] = "SINGLE_BEST_STATEMENT"
assert "SIMPLE_ITEM_OVERUSE" in codes(simple)

killer = copy.deepcopy(good)
killer["set_intent"] = "ADVANCED"
for it in killer["items"][:20]:
    if it["actual_difficulty"] in {"D4", "D5"}:
        it["complexity_features"] = ["HIDDEN_KNOWLEDGE", "DATA_COMPUTE", "CROSS_COMPARE"]
assert "ADVANCED_SET_TOO_SIMPLE" in codes(killer)

notrans = copy.deepcopy(good)
notrans["items"][3]["key_transform"] = ""
assert "KEY_TRANSFORM_MISSING" in codes(notrans)

# ---- §19 + §20 (2026-12-04): <보기> combination design, calibrated on 평가원/학평 papers
def combo_item(base, combos, truth=(True, False, True, True), answer=3, easiest="ㄱ", doubt=None, levels=None):
    base.update(box_truth=list(truth), option_combos=combos, correct_option=answer, easiest_statement=easiest,
                true_doubt=doubt if doubt is not None else {"ㄱ": "LOW", "ㄷ": "HIGH", "ㄹ": "MID"},
                statement_level=levels if levels is not None else {"ㄱ": "EASY", "ㄴ": "HARD", "ㄷ": "MID", "ㄹ": "MID"})

GOOD_COMBOS = ["ㄱ, ㄷ", "ㄷ, ㄹ", "ㄱ, ㄷ, ㄹ", "ㄱ, ㄴ, ㄷ, ㄹ", "ㄱ, ㄴ, ㄹ"]
combo_ok = copy.deepcopy(good)
combo_item(combo_ok["items"][8], GOOD_COMBOS)
r = mod.analyze(combo_ok)
assert r["status"] == "PASS", r["findings"]
assert r["ARC_N_COMBO_DESIGN"] == "PASS" and r["report"]["COMBO_DESIGN"]["PER_ITEM"]["N-009"]["decisive"] == 3
assert mod.analyze(good)["ARC_N_COMBO_DESIGN"] == "NOT_APPLICABLE"

TEMPLATE_24 = ["ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄴ, ㄹ", "ㄷ, ㄹ"]  # 학평 통합사회 uses this in 78% of <보기> items
real_like = copy.deepcopy(good)  # 평가원/학평 shape: decisive 2, but both shortest paths run through a HARD statement
combo_item(real_like["items"][8], TEMPLATE_24, truth=(False, True, True, False), answer=3,
           doubt={"ㄴ": "MID", "ㄷ": "HIGH"}, levels={"ㄱ": "EASY", "ㄴ": "MID", "ㄷ": "HARD", "ㄹ": "HARD"})
r = mod.analyze(real_like)
assert r["status"] == "PASS", r["findings"]

real8 = copy.deepcopy(good)  # real defect: 롤스·노직 심화30 v2 item 8 — one statement fixes the answer
combo_item(real8["items"][8], ["ㄱ, ㄴ", "ㄴ, ㄷ", "ㄴ, ㄹ", "ㄱ, ㄷ, ㄹ", "ㄴ, ㄷ, ㄹ"], answer=4)
c = codes(real8)
assert {"COMBO_DECIDED_TOO_EARLY", "SINGLE_STATEMENT_COLLAPSE"} <= c, c

easy_path = copy.deepcopy(good)  # real defect: 롤스·노직 v2 — two easy recall statements settle the answer
combo_item(easy_path["items"][8], TEMPLATE_24, truth=(False, True, True, False), answer=3,
           levels={"ㄱ": "EASY", "ㄴ": "EASY", "ㄷ": "HARD", "ㄹ": "MID"})
c = codes(easy_path)
assert "HARD_STATEMENT_AVOIDABLE" in c and "COMBO_DECIDED_TOO_EARLY" not in c, c

nolevel = copy.deepcopy(good)
combo_item(nolevel["items"][8], GOOD_COMBOS, levels={})
assert "STATEMENT_LEVEL_MISSING" in codes(nolevel)

dead = copy.deepcopy(good)
combo_item(dead["items"][8], ["ㄱ, ㄷ", "ㄱ, ㄹ", "ㄱ, ㄷ, ㄹ", "ㄱ, ㄴ, ㄷ, ㄹ", "ㄱ, ㄴ, ㄹ"])
assert "COMBO_STATEMENT_DEAD" in codes(dead)

obvious = copy.deepcopy(good)
combo_item(obvious["items"][8], GOOD_COMBOS, doubt={"ㄱ": "LOW", "ㄷ": "LOW", "ㄹ": "MID"})
assert "COMBO_TRUE_TOO_OBVIOUS" in codes(obvious)

wrongkey = copy.deepcopy(good)
combo_item(wrongkey["items"][8], GOOD_COMBOS, answer=1)
assert "COMBO_KEY_MISMATCH" in codes(wrongkey)

mono = copy.deepcopy(good)  # every combo item uses one template with one key size
for idx in (3, 5, 9, 13, 15, 17):
    combo_item(mono["items"][idx], GOOD_COMBOS)
c = codes(mono)
assert {"COMBO_KEY_SIZE_MONOTONE", "COMBO_TEMPLATE_MONOTONE"} <= c, c

skew = copy.deepcopy(good)  # every statement true -> students learn "all true" pays
ALL_TRUE = ["ㄱ", "ㄴ", "ㄱ, ㄷ", "ㄴ, ㄷ", "ㄱ, ㄴ, ㄷ"]
for idx in (3, 5, 9, 13, 15):
    combo_item(skew["items"][idx], ALL_TRUE, truth=(True, True, True), answer=5,
               doubt={"ㄷ": "HIGH"}, levels={"ㄱ": "EASY", "ㄴ": "MID", "ㄷ": "HARD"})
assert "COMBO_TRUTH_SKEW" in codes(skew)

# ---- §20 (2026-12-04): option-surface patterns from 평가원/학평 papers
lure = copy.deepcopy(good)  # key repeats the passage more than every distractor (영어 학평: distractors carry the echo)
lure["items"][5].update(stimulus_text=RAWLS_PSG, correct_option=2, option_texts=[
    "직책은 개방되어야 한다.", "공정한 조건에서 합의된 원칙에 따른 분배는 정의롭다.", "재능은 사회의 공동 자산이다.",
    "최소 수혜자의 처지가 기준이다.", "자유는 평등보다 우선한다."])
assert "KEY_IS_MAX_ECHO" in codes(lure)

link = copy.deepcopy(good)  # 평가원 국어 3점형: premise quoted correctly, error in the inference step
link["items"][8].update(option_form="PREMISE_INFERENCE")
for x in link["items"][8]["distractors"]:
    x["error_locus"] = "PREMISE"
assert "LINK_ERROR_SHORT" in codes(link)
link_ok = copy.deepcopy(link)
for x in link_ok["items"][8]["distractors"][:2]:
    x["error_locus"] = "LINK"
assert "LINK_ERROR_SHORT" not in codes(link_ok)

unref = copy.deepcopy(good)  # 해설 says "알 수 없다" for <5% of wrong options; ours leans on it
for it in unref["items"][:20]:
    for x in it["distractors"]:
        x["refute_type"] = "NOT_STATED" if x["option"] <= 2 else "CONTRADICTED"
assert "DISTRACTOR_UNREFUTABLE" in codes(unref)

pos = copy.deepcopy(good)
for i, it in enumerate(pos["items"][:20]):
    it["correct_option"] = 3 if i < 12 else (i % 5) + 1
assert "ANSWER_POSITION_SKEW" in codes(pos)

longkey = copy.deepcopy(good)
for i, it in enumerate(longkey["items"][:20]):
    it["correct_option"] = i % 5 + 1
    texts = ["짧은 선지"] * 5
    texts[i % 5] = "정답 선지만 조건을 모두 갖춘 긴 문장이다"
    it["option_texts"] = texts
assert "KEY_LONGEST_BIAS" in codes(longkey)

nohide = copy.deepcopy(good)  # SCI/SOC: identity of A~C / (가) / 갑·을 always given away
for it in nohide["items"][:20]:
    it["hidden_mapping"] = False
assert "HIDDEN_MAPPING_SHORT" in codes(nohide)

korneg = copy.deepcopy(kor)
for it in korneg["items"][:20]:
    it["stem_polarity"] = "POSITIVE"
assert "KOR_NEG_STEM_OUT_OF_BAND" in codes(korneg)

# ---- §21 (2026-12-04): hard-school 내신 calibration
korwide = copy.deepcopy(kor)  # 12/20 = 60% negative stems: hard-school 국어 level, inside the widened band
for idx in (1, 3, 9, 11):
    korwide["items"][idx]["stem_polarity"] = "NEGATIVE"
assert "KOR_NEG_STEM_OUT_OF_BAND" not in codes(korwide), codes(korwide)

plaintop = copy.deepcopy(good)  # HIS D5 without a period-between / multi-source step
plaintop["subject"] = "HIS"
plaintop["items"][18]["complexity_features"] = ["HIDDEN_KNOWLEDGE", "CONDITION_CHANGE", "UNSEEN_CASE"]
assert "SCHOOL_TOP_ITEM_PLAIN" in codes(plaintop)
histop = copy.deepcopy(plaintop)
histop["items"][18]["complexity_features"] = ["HIDDEN_KNOWLEDGE", "PERIOD_BETWEEN", "UNSEEN_CASE"]
assert "SCHOOL_TOP_ITEM_PLAIN" not in codes(histop)

pts = copy.deepcopy(good)  # decimal school weighting: D4+ items carry the top points
for it in pts["items"][:20]:
    it["points"] = {"D1": 2.1, "D2": 2.6, "D3": 3.3, "D4": 4.2, "D5": 4.9}[it["actual_difficulty"]]
assert "POINT_WEIGHT_MISMATCH" not in codes(pts), codes(pts)
badpts = copy.deepcopy(pts)
badpts["items"][1]["points"] = 5.0  # a D1 item is the highest-scoring item
assert "POINT_WEIGHT_MISMATCH" in codes(badpts)

eng = copy.deepcopy(good)
eng["subject"] = "ENG"
eng_codes = {f["code"]: f["severity"] for f in mod.analyze(eng)["findings"]}
assert eng_codes.get("ENG_SCHOOL_FORMAT_SHORT") == "WARN", eng_codes
eng["items"][16]["school_format"] = "GRAMMAR_CONTEXT_MIX"
assert "ENG_SCHOOL_FORMAT_SHORT" not in codes(eng)
print("ARC_N_BALANCE_GATE_V1.1 smoke: PASS (34 fault injections blocked, 평가원-shaped <보기> item passes, "
      "school-calibrated weighting passes)")
