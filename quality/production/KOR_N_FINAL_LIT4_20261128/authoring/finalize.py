#!/usr/bin/env python3
"""After build.py: set item difficulty = blind round-5 rating and write ../blind_review.yaml."""
import hashlib
from pathlib import Path
import yaml

B = Path(__file__).resolve().parent.parent
R5 = B / "blind_round5"
blind = []
for f in ("blind_review_01_40.yaml", "blind_review_41_80.yaml"):
    blind += yaml.safe_load((R5 / f).read_text(encoding="utf-8"))["items"]
by = {b["item_id"]: b for b in blind}

bundle = yaml.safe_load((B / "items.yaml").read_text(encoding="utf-8"))
for it in bundle["items"]:
    b = by[it["item_id"]]
    assert int(b["answer"]) == int(it["answer"]), it["item_id"]
    it["difficulty"] = b["difficulty"]
    it["reasoning_steps"] = {"D2": 1, "D3": 2, "D4": 3}[b["difficulty"]]
    it["immediate_elimination"] = {"D2": 2, "D3": 1, "D4": 1}[b["difficulty"]]
SCOPE = {"S1": "보충자료 Ⅰ. 문학 보충 1쪽 남석하 「원유가」", "S2": "보충자료 Ⅰ. 문학 보충 2~3쪽 하근찬 「조상의 문집」",
         "S3": "보충자료 Ⅰ. 문학 보충 3쪽 오세영 「보석 1」", "S4": "보충자료 Ⅰ. 문학 보충 3~4쪽 「보석 1」·김기택 「얼굴」"}
bundle["item_count"] = len(bundle["items"])
bundle["source_composition"] = {
    "policy_version": "ARC-SOURCE-MIX-V1.0",
    "note": "All 80 items are AI_ORIGINAL written on the school supplement text. 2026.10 고1 학평 [34~45] axes were used only as design reference via the Drive master DB summary; the official EBSi PDFs were not opened in this session, so no item is recorded as a past-exam variant. The 70/30 target is therefore NOT met and production stays BLOCKED (draft only)."}
for it in bundle["items"]:
    it["provenance"] = {"mode": "AI_ORIGINAL",
                        "school_scope_refs": ["ops/exams/DONGBUK_2026_2_FINAL_SCOPE_NOTICE.yaml#KOR 보충 프린트 전범위", SCOPE[it["set"]]],
                        "design_purpose": f"{it['family']} / {it['coverage']}"}
(B / "items.yaml").write_text(yaml.safe_dump(bundle, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")

POST_EDITS = [
    "10, 19, 25, 38, 47, 49, 60, 66, 67, 68, 79: final period added to two-part options (no wording or order change)",
    "65 ㄱ: '㉠과 ㉤은 모두 감각이나 대상이 다른 것으로 옮겨 가거나 바뀌는 표현이다' -> '㉠은 시각을 촉각으로 옮겨 표현하고, ㉤은 햇빛이 살로 바뀌는 비현실적 변화를 그린다' (truth value unchanged: TRUE; blind flag e addressed)",
]
adjud = {"KOR-NF4-010": {"e": "missing final periods fixed post-blind"},
         "KOR-NF4-065": {"e": "statement ㄱ reworded post-blind; truth unchanged"}}
items = []
for b in blind:
    rec = {k: b[k] for k in ("item_id", "answer", "first_pass_top3", "second_best", "difficulty", "confidence", "flags")}
    if b.get("flag_reasons"):
        rec["flag_reasons"] = b["flag_reasons"]
    if b["item_id"] in adjud:
        rec["flag_adjudication"] = adjud[b["item_id"]]
    items.append(rec)
manuscript = Path("/tmp/claude-0/-home-user-ARC-System/41c489c2-864e-5a02-81e4-8531b09e112d/scratchpad/blind5/student_manuscript.md")
sha = hashlib.sha256(manuscript.read_bytes()).hexdigest() if manuscript.exists() else "see blind_round5"
out = {
    "review_id": "KOR-N-FINAL-LIT4-BLIND-R5",
    "reviewer": "two independent blind reviewer agents (fresh context each, items 1-40 / 41-80), student_manuscript.md only. Same model family as the author; not a different provider.",
    "rounds": 5,
    "rounds_history": "R1 70/10/0 (D2/D3/D4), R2 69/11/0, R3 47/31/2, R4 49/30/1, R5 38/42/0; every round 80/80 keys matched. Each round reviewed a new manuscript revision; earlier matches were not inherited.",
    "user_direction": "2026-11-28 user chose to stop at R5 ('하 이대로 마무리해'); D4 share below the 15% ARC_N band is accepted as a draft-only limitation.",
    "manuscript_sha256": sha,
    "excluded_inputs": ["ANSWER_KEY", "PASS_A", "AUTHOR_INTENT", "TARGET_DIFFICULTY", "items.yaml", "authoring/*"],
    "difficulty_rule": "item difficulty = blind R5 rating",
    "post_blind_edits": POST_EDITS,
    "known_unfixed_notes": [
        "38/60/79: parts of the key are restated in other items' options (cross-item leak, flag c)",
        "「보석 1」 carries 40 items over 13 lines; several points recur across items",
    ],
    "items": items,
}
(B / "blind_review.yaml").write_text(yaml.safe_dump(out, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
from collections import Counter
print(Counter(it["difficulty"] for it in bundle["items"]))
