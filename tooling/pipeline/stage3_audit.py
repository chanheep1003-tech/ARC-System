"""Stage 3: Context-isolated Blind Solver & Adversarial Auditor with 2-loop repair/quarantine."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Sequence

from tooling.pipeline.config import PipelineConfig
from tooling.pipeline.gemini_client import LLMClient
from tooling.pipeline.schemas import (
    AdversarialAuditBatch,
    AdversarialAuditItem,
    ArcCoreBundle,
    ArcFinalBundle,
    ArcNBundle,
    AuditDefect,
    BatchAuditSummary,
    BlindSolveBatch,
    BlindSolveItem,
    CoreAuditReport,
    MaterialSetSpec,
    UnitBlueprint,
)
from tooling.pipeline.stage2_generate import repair_core_bundle, repair_failed_items


FORBIDDEN_BLIND_KEYS = {
    "answer",
    "second_best",
    "answer_logic",
    "distractor_analyses",
    "difficulty",
    "balance",
    "reasoning_steps",
    "immediate_elimination",
    "source_citations",
    "scope_refs",
    "evidence_tags_separated",
    "source_origin",
    "past_exam_ref",
}


def build_blind_payload(
    items: Sequence[Any],
    sets: Sequence[MaterialSetSpec],
) -> dict[str, Any]:
    """Strip all answer keys, solutions, and author metadata before Blind Solver call."""
    blind_items: list[dict[str, Any]] = []
    for it in items:
        row: dict[str, Any] = {
            "item_id": it.item_id,
            "set_id": it.set_id,
            "stem": it.stem,
            "passage": list(it.passage),
            "view": list(it.view) if it.view else None,
            "table": it.table.model_dump() if it.table else None,
            "options": list(it.options),
        }
        if hasattr(it, "points"):
            row["points"] = it.points
        blind_items.append(row)
    return {
        "sets": [s.model_dump() for s in sets],
        "items": blind_items,
    }


def build_adversarial_payload(
    items: Sequence[Any],
    sets: Sequence[MaterialSetSpec],
    blueprint: UnitBlueprint,
) -> dict[str, Any]:
    return {
        "blueprint": blueprint.model_dump(),
        "sets": [s.model_dump() for s in sets],
        "items": [it.model_dump() for it in items],
    }


def _evaluate_item_failures(
    items: Sequence[Any],
    blind_map: dict[str, BlindSolveItem],
    adv_map: dict[str, AdversarialAuditItem],
) -> tuple[list[str], int]:
    failed_ids: list[str] = []
    blind_mismatch_count = 0
    for it in items:
        iid = it.item_id
        b = blind_map.get(iid)
        a = adv_map.get(iid)
        item_failed = False
        if b is None:
            item_failed = True
        else:
            if b.derived_answer != it.answer:
                blind_mismatch_count += 1
                item_failed = True
            b_flags = set(b.flags)
            if b_flags & {"a", "b", "d", "e"}:
                item_failed = True
            if it.difficulty in {"D3", "D4", "D5"} and "c" in b_flags:
                item_failed = True
        if a is None or a.verdict != "PASS":
            item_failed = True
        if item_failed:
            failed_ids.append(iid)
    return failed_ids, blind_mismatch_count


def audit_problem_bundle(
    cfg: PipelineConfig,
    client: LLMClient,
    *,
    module: str,
    bundle: ArcNBundle | ArcFinalBundle,
    blueprint: UnitBlueprint,
    prefix: str,
    store_name: str | None,
    run_dir: Path,
) -> tuple[ArcNBundle | ArcFinalBundle, dict[str, BlindSolveItem], dict[str, AdversarialAuditItem], BatchAuditSummary]:
    """Run context-isolated Blind Solver + Adversarial Auditor with up to max_repair_loops repairs."""
    current = bundle
    max_loops = cfg.limits.max_repair_loops
    blind_map: dict[str, BlindSolveItem] = {}
    adv_map: dict[str, AdversarialAuditItem] = {}
    loop_history: list[dict[str, Any]] = []
    failed_ids: list[str] = []
    blind_mismatch_count = 0

    for loop_idx in range(max_loops + 1):
        blind_payload = build_blind_payload(current.items, current.sets)
        blind_prompt = (
            f"[STAGE 3A: CONTEXT-ISOLATED BLIND SOLVER - {module} - LOOP {loop_idx}]\n"
            "정답과 해설 없이 오직 학생용 문항과 원문 자료만으로 각 문항을 독립 풀이하라.\n"
            "flags 규칙: a=복수정답 의심, b=정답 없음 의심, c=정답이 지나치게 자명함, d=교육과정/원문 범위 이탈 의심, e=AI식 상투적 문체.\n\n"
            f"{json.dumps(blind_payload, ensure_ascii=False, indent=2)}"
        )
        blind_batch = client.call_isolated_structured(
            prefix=prefix,
            task_prompt=blind_prompt,
            schema_cls=BlindSolveBatch,
            thinking_level=cfg.gemini.thinking.stage3_blind_solver,
            store_name=store_name,
        )
        blind_map = {b.item_id: b for b in blind_batch.items}

        adv_payload = build_adversarial_payload(current.items, current.sets, blueprint)
        adv_prompt = (
            f"[STAGE 3B: CONTEXT-ISOLATED ADVERSARIAL AUDITOR - {module} - LOOP {loop_idx}]\n"
            "출제자의 자기정당화를 차단하기 위한 적대적 검수자다. 아래 항목을 엄격히 재검증하라:\n"
            "1. math_formula_ok: 수식·화학식·단위·양적 계산 일관성\n"
            "2. unique_answer_ok: 경계 조건 위반 또는 반례로 인한 복수정답/무정답 여부\n"
            "3. ambiguity_ok: 발문·선지 중의성 여부\n"
            "4. curriculum_2022_g1_ok: 2022 개정 교육과정 고1 범위 이탈 여부\n"
            "5. source_grounding_ok: 원문 근거 누락 또는 왜곡 여부\n"
            "6. tag_separation_ok: [EXTRACTED] 사실과 [INFERRED] 추론 혼용 여부\n"
            "하나라도 False면 verdict='FAIL'과 구체적 defects를 반환하라.\n\n"
            f"{json.dumps(adv_payload, ensure_ascii=False, indent=2)}"
        )
        adv_batch = client.call_isolated_structured(
            prefix=prefix,
            task_prompt=adv_prompt,
            schema_cls=AdversarialAuditBatch,
            thinking_level=cfg.gemini.thinking.stage3_adversarial_auditor,
            store_name=store_name,
        )
        adv_map = {a.item_id: a for a in adv_batch.items}

        failed_ids, blind_mismatch_count = _evaluate_item_failures(current.items, blind_map, adv_map)
        loop_history.append(
            {
                "loop_index": loop_idx,
                "failed_ids": failed_ids,
                "blind_mismatch_count": blind_mismatch_count,
                "blind": [b.model_dump() for b in blind_batch.items],
                "adversarial": [a.model_dump() for a in adv_batch.items],
            }
        )
        if not failed_ids:
            break
        if loop_idx < max_loops:
            current = repair_failed_items(
                cfg,
                client,
                module=module,
                bundle=current,
                failed_ids=failed_ids,
                blind_map=blind_map,
                audit_map=adv_map,
                blueprint=blueprint,
                prefix=prefix,
                store_name=store_name,
                loop_index=loop_idx + 1,
            )

    rejected_ids: list[str] = []
    if failed_ids:
        rejected_set = set(failed_ids)
        rejected_items = [it for it in current.items if it.item_id in rejected_set]
        kept_items = [it for it in current.items if it.item_id not in rejected_set]
        rejected_ids = [it.item_id for it in rejected_items]
        rejected_payload = [
            {
                "item": it.model_dump(),
                "blind": blind_map[it.item_id].model_dump() if it.item_id in blind_map else None,
                "adversarial": adv_map[it.item_id].model_dump() if it.item_id in adv_map else None,
            }
            for it in rejected_items
        ]
        (run_dir / f"rejected_{module.lower()}.json").write_text(
            json.dumps(rejected_payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        current = current.model_copy(update={"items": kept_items})

    passed_ids = [it.item_id for it in current.items]
    status = "PASS" if not rejected_ids else "PARTIAL_REJECTED"
    summary = BatchAuditSummary(
        module=module,  # type: ignore[arg-type]
        loop_index=len(loop_history) - 1,
        passed_ids=passed_ids,
        failed_ids=failed_ids,
        rejected_ids=rejected_ids,
        blind_mismatch_count=blind_mismatch_count,
        status=status,  # type: ignore[arg-type]
    )
    (run_dir / f"audit_{module.lower()}.json").write_text(
        json.dumps(
            {"summary": summary.model_dump(), "loops": loop_history},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return current, blind_map, adv_map, summary


def audit_core_bundle(
    cfg: PipelineConfig,
    client: LLMClient,
    *,
    core: ArcCoreBundle,
    blueprint: UnitBlueprint,
    prefix: str,
    store_name: str | None,
    run_dir: Path,
) -> tuple[ArcCoreBundle, CoreAuditReport]:
    current = core
    report = CoreAuditReport(
        verdict="FAIL",
        source_grounding_ok=False,
        tag_separation_ok=False,
        curriculum_2022_g1_ok=False,
    )
    loop_logs: list[dict[str, Any]] = []

    for loop_idx in range(cfg.limits.max_repair_loops + 1):
        missing_facts = current.validate_extracted_coverage(blueprint)
        prompt = (
            f"[STAGE 3: CONTEXT-ISOLATED CORE AUDITOR - LOOP {loop_idx}]\n"
            f"기계적 누락 fact_id 검사 결과: {missing_facts}\n"
            "아래 ARC CORE 요약본이 원문 근거(source_grounding_ok), [EXTRACTED]/[INFERRED] 분리(tag_separation_ok), "
            "2022 개정 고1 범위(curriculum_2022_g1_ok)를 만족하는지 엄격히 감사하라.\n\n"
            f"=== CORE BUNDLE ===\n{current.model_dump_json(indent=2)}\n\n"
            f"=== UNIT BLUEPRINT ===\n{blueprint.model_dump_json(indent=2)}"
        )
        report = client.call_isolated_structured(
            prefix=prefix,
            task_prompt=prompt,
            schema_cls=CoreAuditReport,
            thinking_level=cfg.gemini.thinking.stage3_adversarial_auditor,
            store_name=store_name,
        )
        if missing_facts and report.verdict == "PASS":
            report = report.model_copy(
                update={
                    "verdict": "FAIL",
                    "source_grounding_ok": False,
                    "defects": [
                        *report.defects,
                        AuditDefect(
                            code="EXTRACTED_FACT_MISSING",
                            severity="FAIL",
                            detail=f"Missing extracted fact IDs: {missing_facts}",
                            fix_instruction="Add all missing extracted facts to sections and coverage_trace.",
                        ),
                    ],
                }
            )
        loop_logs.append(
            {"loop_index": loop_idx, "missing_facts": missing_facts, "report": report.model_dump()}
        )
        if not missing_facts and report.verdict == "PASS":
            break
        if loop_idx < cfg.limits.max_repair_loops:
            current = repair_core_bundle(
                cfg,
                client,
                core=current,
                audit_report=report,
                missing_facts=missing_facts,
                blueprint=blueprint,
                prefix=prefix,
                store_name=store_name,
                loop_index=loop_idx + 1,
            )

    (run_dir / "audit_arc_core.json").write_text(
        json.dumps({"final_report": report.model_dump(), "loops": loop_logs}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return current, report
