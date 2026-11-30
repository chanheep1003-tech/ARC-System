"""Stage 2: Module generation (ARC CORE, ARC N°, ARC FINAL) with Golden Samples & partial repair."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Sequence

from tooling.pipeline.config import PipelineConfig, normalize_module, normalize_subject
from tooling.pipeline.gemini_client import LLMClient
from tooling.pipeline.schemas import (
    AdversarialAuditItem,
    ArcCoreBundle,
    ArcFinalBundle,
    ArcFinalItem,
    ArcNBundle,
    ArcNItem,
    BlindSolveItem,
    CoreAuditReport,
    SchoolExamProfile,
    UnitBlueprint,
)
from tooling.pipeline.stage1_sync_graph import extract_text_from_file


ALLOWED_GOLDEN_EXTS = {".md", ".txt", ".yaml", ".yml", ".json", ".pdf"}
MAX_GOLDEN_CHARS = 12000


def load_golden_samples(cfg: PipelineConfig, module: str) -> str:
    mod = normalize_module(module)
    gdir = cfg.golden_samples_dir(mod)
    if not gdir.is_dir():
        return "(No golden samples found in 00_GOLDEN_SAMPLES; strictly follow JSON schema and quality gates.)"
    files = [
        f for f in sorted(gdir.iterdir())
        if f.is_file() and f.suffix.lower() in ALLOWED_GOLDEN_EXTS
    ][: cfg.limits.golden_samples_per_module]
    if not files:
        return "(No golden samples found in 00_GOLDEN_SAMPLES; strictly follow JSON schema and quality gates.)"

    chunks: list[str] = []
    for f in files:
        text, _ = extract_text_from_file(f)
        chunks.append(f"--- GOLDEN SAMPLE ({mod}): {f.name} ---\n{text[:MAX_GOLDEN_CHARS]}")
    return "\n\n".join(chunks)


def generate_core(
    cfg: PipelineConfig,
    client: LLMClient,
    *,
    blueprint: UnitBlueprint,
    prefix: str,
    store_name: str | None,
    batch_id: str,
    run_dir: Path,
) -> ArcCoreBundle:
    subj = normalize_subject(blueprint.subject)
    meta = cfg.subject_meta(subj)
    golden = load_golden_samples(cfg, "ARC_CORE")
    prompt = (
        f"[STAGE 2: GENERATE ARC_CORE]\n"
        f"batch_id={batch_id}, subject={subj}, course={meta.course}, unit={blueprint.unit}, school_line={meta.default_school} 1학년\n"
        "규칙:\n"
        "1. blueprint.extracted_facts의 모든 fact_id를 coverage_trace(evidence_tag='EXTRACTED')에 누락 없이 100% 반영하라(누락률 0%).\n"
        "2. 조건-결과 구조 개념 압축 + 출제 함정 포인트(discriminations) + 참/거짓 판별(option_checks)을 포함하라.\n"
        "3. 학생용 본문(heading, prose, callouts, tables, contrasts, discriminations, option_checks)에 '[EXTRACTED]', '[INFERRED]', 'CONCEPT_ID', 'D1~D5' 등 내부 메타데이터를 절대 노출하지 마라.\n\n"
        f"=== UNIT BLUEPRINT ===\n{blueprint.model_dump_json(indent=2)}\n\n"
        f"=== GOLDEN SAMPLES ===\n{golden}"
    )
    bundle = client.generate_structured(
        prefix=prefix,
        task_prompt=prompt,
        schema_cls=ArcCoreBundle,
        thinking_level=cfg.gemini.thinking.stage2_generate,
        store_name=store_name,
    )
    bundle = bundle.model_copy(update={"batch_id": batch_id, "subject": subj, "unit": blueprint.unit, "course": meta.course})
    (run_dir / "raw_core.json").write_text(bundle.model_dump_json(indent=2), encoding="utf-8")
    return bundle


def generate_n(
    cfg: PipelineConfig,
    client: LLMClient,
    *,
    blueprint: UnitBlueprint,
    prefix: str,
    store_name: str | None,
    batch_id: str,
    run_dir: Path,
    item_count: int = 10,
) -> ArcNBundle:
    subj = normalize_subject(blueprint.subject)
    meta = cfg.subject_meta(subj)
    golden = load_golden_samples(cfg, "ARC_N")
    prompt = (
        f"[STAGE 2: GENERATE ARC_N]\n"
        f"batch_id={batch_id}, subject={subj}, course={meta.course}, unit={blueprint.unit}, item_count={item_count}\n"
        "고난도·고경쟁도 ARC N° 문항 세트를 생성하라:\n"
        "1. 모든 문항은 5지선다이며, source_citations(원문 근거 위치), answer_logic(정답 논리), distractor_analyses(선지 1~5 전원, 오답 4개 각각 trap_type 필수), evidence_tags_separated=True를 강제한다.\n"
        "2. 정답 번호(1~5)는 편중 없이 분포시키고(동일 번호 3연속 금지), 선지 길이 편향(정답만 유독 1.25배 이상 긴 경우)을 금지한다.\n"
        "3. 발문 종결어미 3연속 반복 금지, 부정형 발문('옳지 않은/적절하지 않은') 20% 이하, 4개 이상 서로 다른 출제 유형(family) 사용.\n"
        "4. ADVANCED_DISCRIMINATION 문항 비중 20~30%, D3+ 문항은 STRONG 오답 최소 2개 확보.\n"
        "5. 학생용 텍스트(stem, passage, view, table, options)에 내부 QA 용어 및 '[EXTRACTED]'/'[INFERRED]' 태그를 절대 노출하지 마라.\n\n"
        f"=== UNIT BLUEPRINT ===\n{blueprint.model_dump_json(indent=2)}\n\n"
        f"=== GOLDEN SAMPLES ===\n{golden}"
    )
    bundle = client.generate_structured(
        prefix=prefix,
        task_prompt=prompt,
        schema_cls=ArcNBundle,
        thinking_level=cfg.gemini.thinking.stage2_generate,
        store_name=store_name,
    )
    bundle = bundle.model_copy(update={"batch_id": batch_id, "subject": subj, "unit": blueprint.unit, "course": meta.course})
    (run_dir / "raw_n.json").write_text(bundle.model_dump_json(indent=2), encoding="utf-8")
    return bundle


def extract_school_profile(
    cfg: PipelineConfig,
    client: LLMClient,
    *,
    subject: str,
    prefix: str,
    store_name: str | None,
    past_exam_files: list[Path],
    run_dir: Path,
) -> SchoolExamProfile:
    subj = normalize_subject(subject)
    excerpts: list[str] = []
    for p in past_exam_files[:3]:
        txt, _ = extract_text_from_file(p)
        excerpts.append(f"--- EXAM: {p.name} ---\n{txt[:12000]}")
    exam_blob = "\n\n".join(excerpts) if excerpts else "(과목 File Search Store의 기출 문서를 참조하라.)"
    prompt = (
        f"[STAGE 2A: EXTRACT SCHOOL EXAM PROFILE]\n"
        f"대상: 동북고등학교 1학년 {cfg.subject_meta(subj).course} ({subj})\n"
        "과거 기출 원안지에서 발문 형식 비율, 선지 길이 통계, 자료 제시 유형 비율(표/그래프/실험/텍스트), 난이도 곡선(D1~D5), 배점 분포만 구조적으로 추출하라.\n"
        "특정 교사 스타일 예측은 금지하며, 난이도 보정 및 형식 구조 프로파일만 반환하라.\n\n"
        f"{exam_blob}"
    )
    profile = client.generate_structured(
        prefix=prefix,
        task_prompt=prompt,
        schema_cls=SchoolExamProfile,
        thinking_level=cfg.gemini.thinking.stage2_generate,
        store_name=store_name,
    )
    (run_dir / "school_exam_profile.json").write_text(profile.model_dump_json(indent=2), encoding="utf-8")
    return profile


def generate_final(
    cfg: PipelineConfig,
    client: LLMClient,
    *,
    blueprint: UnitBlueprint,
    profile: SchoolExamProfile,
    prefix: str,
    store_name: str | None,
    batch_id: str,
    run_dir: Path,
    item_count: int = 10,
) -> ArcFinalBundle:
    subj = normalize_subject(blueprint.subject)
    meta = cfg.subject_meta(subj)
    golden = load_golden_samples(cfg, "ARC_FINAL")
    prompt = (
        f"[STAGE 2B: GENERATE ARC_FINAL]\n"
        f"batch_id={batch_id}, subject={subj}, course={meta.course}, unit={blueprint.unit}, item_count={item_count}\n"
        "고정된 SchoolExamProfile의 발문 형식·자료 비율·난이도 곡선·배점 합계(100점)에 맞춰 실전 시험 세트를 생성하라.\n"
        "난이도·형식 게이트 준수: D1+D2 비중 25% 이하, D4+D5 비중 30% 이상, 후반 30% 구간에 D4 이상 최소 1문항 배치, 연속 LONG 문항 2개 이하, 정답 번호(1~5) 균등 분포.\n"
        "모든 문항에 points, time_class, 원문 근거, 정답 논리, 4개 오답 각각의 trap_type, evidence_tags_separated=True를 강제한다.\n\n"
        f"=== SCHOOL EXAM PROFILE ===\n{profile.model_dump_json(indent=2)}\n\n"
        f"=== UNIT BLUEPRINT ===\n{blueprint.model_dump_json(indent=2)}\n\n"
        f"=== GOLDEN SAMPLES ===\n{golden}"
    )
    bundle = client.generate_structured(
        prefix=prefix,
        task_prompt=prompt,
        schema_cls=ArcFinalBundle,
        thinking_level=cfg.gemini.thinking.stage2_generate,
        store_name=store_name,
    )
    bundle = bundle.model_copy(
        update={
            "batch_id": batch_id,
            "subject": subj,
            "unit": blueprint.unit,
            "course": meta.course,
            "profile": profile,
        }
    )
    (run_dir / "raw_final.json").write_text(bundle.model_dump_json(indent=2), encoding="utf-8")
    return bundle


def repair_failed_items(
    cfg: PipelineConfig,
    client: LLMClient,
    *,
    module: str,
    bundle: ArcNBundle | ArcFinalBundle,
    failed_ids: list[str],
    blind_map: dict[str, BlindSolveItem],
    audit_map: dict[str, AdversarialAuditItem],
    blueprint: UnitBlueprint,
    prefix: str,
    store_name: str | None,
    loop_index: int,
) -> ArcNBundle | ArcFinalBundle:
    """Regenerate ONLY failed items using their defect reports, keeping passed items immutable."""
    failed_set = set(failed_ids)
    failure_payload: list[dict[str, Any]] = []
    for it in bundle.items:
        if it.item_id not in failed_set:
            continue
        b = blind_map.get(it.item_id)
        a = audit_map.get(it.item_id)
        failure_payload.append(
            {
                "item": it.model_dump(),
                "blind_solve": b.model_dump() if b else None,
                "adversarial_audit": a.model_dump() if a else None,
            }
        )

    prompt = (
        f"[STAGE 2 PARTIAL REPAIR - LOOP {loop_index} - {module}]\n"
        f"아래 실패 문항 {len(failed_ids)}개({', '.join(failed_ids)})만 결함 리포트를 반영해 수정·재생성하라.\n"
        "동일한 item_id와 set_id(해당 시)를 유지하고, 오답 trap_type, 원문 근거, 유일 정답, 2022 개정 고1 범위 준수를 엄격히 만족시켜라.\n\n"
        f"=== FAILURE REPORTS ===\n{json.dumps(failure_payload, ensure_ascii=False, indent=2)}\n\n"
        f"=== UNIT BLUEPRINT ===\n{blueprint.model_dump_json(indent=2)}"
    )
    schema_cls = ArcFinalBundle if isinstance(bundle, ArcFinalBundle) else ArcNBundle
    repaired_bundle = client.generate_structured(
        prefix=prefix,
        task_prompt=prompt,
        schema_cls=schema_cls,
        thinking_level=cfg.gemini.thinking.stage2_generate,
        store_name=store_name,
    )
    repaired_by_id = {it.item_id: it for it in repaired_bundle.items}
    merged_items: list[Any] = []
    for orig in bundle.items:
        if orig.item_id in failed_set and orig.item_id in repaired_by_id:
            merged_items.append(repaired_by_id[orig.item_id])
        else:
            merged_items.append(orig)
    return bundle.model_copy(update={"items": merged_items})


def repair_core_bundle(
    cfg: PipelineConfig,
    client: LLMClient,
    *,
    core: ArcCoreBundle,
    audit_report: CoreAuditReport,
    missing_facts: list[str],
    blueprint: UnitBlueprint,
    prefix: str,
    store_name: str | None,
    loop_index: int,
) -> ArcCoreBundle:
    prompt = (
        f"[STAGE 2 CORE REPAIR - LOOP {loop_index}]\n"
        f"누락된 EXTRACTED fact_id: {missing_facts}\n"
        f"검수 리포트: {audit_report.model_dump_json(indent=2)}\n"
        "누락된 사실을 본문과 coverage_trace에 모두 보완하고 지적된 결함을 수정하라.\n\n"
        f"=== CURRENT CORE ===\n{core.model_dump_json(indent=2)}\n\n"
        f"=== UNIT BLUEPRINT ===\n{blueprint.model_dump_json(indent=2)}"
    )
    repaired = client.generate_structured(
        prefix=prefix,
        task_prompt=prompt,
        schema_cls=ArcCoreBundle,
        thinking_level=cfg.gemini.thinking.stage2_generate,
        store_name=store_name,
    )
    return repaired.model_copy(
        update={
            "batch_id": core.batch_id,
            "subject": core.subject,
            "unit": core.unit,
            "course": core.course,
        }
    )
