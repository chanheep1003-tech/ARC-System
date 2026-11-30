"""Tests for Stage 3 context-isolated Blind Solver, Adversarial Auditor, repair loop, and quarantine."""
from __future__ import annotations

import json
from pathlib import Path

from tooling.pipeline.config import DEFAULT_CONFIG_PATH, load_config
from tooling.pipeline.gemini_client import DryRunMockClient
from tooling.pipeline.schemas import (
    AdversarialAuditBatch,
    AdversarialAuditItem,
    ArcNBundle,
    AuditDefect,
    BlindSolveBatch,
    BlindSolveItem,
)
from tooling.pipeline.stage3_audit import FORBIDDEN_BLIND_KEYS, audit_problem_bundle, build_blind_payload


def test_blind_payload_strips_all_privileged_keys():
    mock = DryRunMockClient()
    n_bundle = mock._n_bundle()
    payload = build_blind_payload(n_bundle.items, n_bundle.sets)
    for item in payload["items"]:
        assert not (set(item.keys()) & FORBIDDEN_BLIND_KEYS)
    serialized = json.dumps(payload, ensure_ascii=False)
    for forbidden in ('"answer":', '"answer_logic":', '"distractor_analyses":', '"second_best":', '"difficulty":'):
        assert forbidden not in serialized


class MismatchThenRepairOrQuarantineClient(DryRunMockClient):
    """Forces item 1 to fail permanently (quarantined after 2 loops) and item 2 to succeed after 1 repair."""

    def __init__(self) -> None:
        super().__init__()
        self.repair_calls = 0

    def generate_structured(self, *, prefix, task_prompt, schema_cls, thinking_level, store_name=None, system_instruction=None):
        self.calls.append({"mode": "generate", "schema": schema_cls.__name__, "thinking_level": thinking_level, "isolated": False})
        if "[STAGE 2 PARTIAL REPAIR" in task_prompt and schema_cls is ArcNBundle:
            self.repair_calls += 1
            bundle = self._n_bundle()
            # Only return requested items; keep item 2 fixed, item 1 still returned
            return bundle
        return super()._dispatch(schema_cls, task_prompt)

    def call_isolated_structured(self, *, prefix, task_prompt, schema_cls, thinking_level, store_name=None, system_instruction=None):
        self.calls.append({"mode": "isolated", "schema": schema_cls.__name__, "thinking_level": thinking_level, "isolated": True})
        if schema_cls is BlindSolveBatch:
            batch = self._blind_batch(task_prompt)
            updated: list[BlindSolveItem] = []
            for b in batch.items:
                if b.item_id == "SCI-N-01":
                    # Permanent blind answer mismatch -> must trigger repair and then quarantine
                    wrong = 2 if b.derived_answer != 2 else 3
                    updated.append(b.model_copy(update={"derived_answer": wrong}))
                elif b.item_id == "SCI-N-02" and self.repair_calls == 0:
                    # Mismatch on loop 0 only, fixed on loop 1
                    wrong = 1 if b.derived_answer != 1 else 2
                    updated.append(b.model_copy(update={"derived_answer": wrong}))
                else:
                    updated.append(b)
            return BlindSolveBatch(items=updated)

        if schema_cls is AdversarialAuditBatch:
            batch = self._adv_batch(task_prompt)
            updated_adv: list[AdversarialAuditItem] = []
            for a in batch.items:
                if a.item_id == "SCI-N-01":
                    updated_adv.append(
                        AdversarialAuditItem(
                            item_id=a.item_id,
                            verdict="FAIL",
                            math_formula_ok=True,
                            unique_answer_ok=False,
                            ambiguity_ok=True,
                            curriculum_2022_g1_ok=True,
                            source_grounding_ok=True,
                            tag_separation_ok=True,
                            counterexample="농도 조건 미명시로 복수정답 성립",
                            defects=[
                                AuditDefect(
                                    code="MULTIPLE_ANSWERS",
                                    severity="FAIL",
                                    detail="조건 누락으로 복수정답 가능",
                                    fix_instruction="온도·농도 조건을 명시하라.",
                                )
                            ],
                        )
                    )
                else:
                    updated_adv.append(a)
            return AdversarialAuditBatch(items=updated_adv)
        return super()._dispatch(schema_cls, task_prompt)


def test_audit_repair_loop_and_quarantine_after_two_failures(tmp_path: Path):
    cfg = load_config(DEFAULT_CONFIG_PATH)
    client = MismatchThenRepairOrQuarantineClient()
    bp = client._blueprint()
    bundle = client._n_bundle()

    final_bundle, blind_map, adv_map, summary = audit_problem_bundle(
        cfg,
        client,
        module="ARC_N",
        bundle=bundle,
        blueprint=bp,
        prefix="PREFIX",
        store_name=None,
        run_dir=tmp_path,
    )

    assert client.repair_calls == 2
    assert summary.status == "PARTIAL_REJECTED"
    assert summary.rejected_ids == ["SCI-N-01"]
    assert "SCI-N-01" not in {it.item_id for it in final_bundle.items}
    assert "SCI-N-02" in {it.item_id for it in final_bundle.items}
    assert len(final_bundle.items) == 9
    assert (tmp_path / "rejected_arc_n.json").is_file()
    # Confirm Stage 3 calls used isolated mode with xhigh thinking
    stage3_calls = [c for c in client.calls if c["isolated"]]
    assert stage3_calls
    assert all(c["thinking_level"] == "xhigh" for c in stage3_calls)
