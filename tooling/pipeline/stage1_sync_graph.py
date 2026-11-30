"""Stage 1: Source sync, text extraction, File Search Store indexing, and graphify blueprint."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import fitz

from tooling.pipeline.config import PipelineConfig, normalize_subject, safe_slug
from tooling.pipeline.gemini_client import LLMClient
from tooling.pipeline.schemas import SourceDocRef, UnitBlueprint


TEXT_EXTS = {".md", ".txt", ".yaml", ".yml", ".json", ".csv"}
MAX_CHARS_PER_DOC = 45000


def _classify_doc_type(path: Path) -> str:
    lower = str(path).lower()
    if any(k in lower for k in ("교과서", "textbook")):
        return "textbook"
    if any(k in lower for k in ("필기", "note", "정리")):
        return "teacher_note"
    if any(k in lower for k in ("기출", "원안지", "past", "exam")):
        return "past_exam"
    if any(k in lower for k in ("학교자료", "학습지", "worksheet", "프린트")):
        return "worksheet"
    return "reference"


def extract_text_from_file(path: Path) -> tuple[str, int]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        doc = fitz.open(path)
        pages = [f"[Page {i + 1}]\n{page.get_text('text').strip()}" for i, page in enumerate(doc)]
        n_pages = len(doc)
        doc.close()
        return "\n\n".join(pages), n_pages
    if suffix in TEXT_EXTS:
        return path.read_text(encoding="utf-8", errors="replace"), 1
    return "", 0


def discover_source_files(
    cfg: PipelineConfig,
    subject: str,
    unit: str,
    explicit_source_dir: Path | None = None,
) -> tuple[list[Path], list[Path]]:
    """Return (unit_source_files, subject_exam_reference_files)."""
    subj = normalize_subject(subject)
    candidates: list[Path] = []
    if explicit_source_dir is not None:
        candidates.append(explicit_source_dir)
    else:
        candidates.extend(
            [
                cfg.raw_unit_sources_dir(subj, unit),
                cfg.unit_sources_dir(subj, unit),
            ]
        )

    unit_files: list[Path] = []
    seen: set[Path] = set()
    for base in candidates:
        if not base.exists():
            continue
        for f in sorted(base.rglob("*")):
            if f.is_file() and f.suffix.lower() in (TEXT_EXTS | {".pdf"}) and f not in seen:
                seen.add(f)
                unit_files.append(f)

    # Also collect 동북고 past exams for subject File Search Store & FINAL profiling
    past_exam_files: list[Path] = []
    for folder_name in (
        "09_2026학년도_1학년_2학기_중간고사_원안지(동북고)",
        "10_2026학년도_1학년_1학기_중간고사_원안지(동북고)",
    ):
        exam_dir = cfg.paths.drive_root / folder_name
        if not exam_dir.is_dir():
            continue
        course_kw = cfg.subject_meta(subj).course.replace("2", "").replace("1", "").strip()
        for f in sorted(exam_dir.glob("*.pdf")):
            if course_kw in f.name or subj in f.name.upper():
                past_exam_files.append(f)

    return unit_files, past_exam_files


def build_deterministic_prefix(
    cfg: PipelineConfig,
    subject: str,
    unit: str,
    extracted_docs: list[dict[str, Any]],
) -> str:
    """Build a byte-stable prefix shared across Stage 1-3 for Implicit Context Caching."""
    meta = cfg.subject_meta(subject)
    lines = [
        "[ARC-SYSTEM IMMUTABLE SOURCE CONTEXT]",
        f"SUBJECT: {normalize_subject(subject)} ({meta.course})",
        f"UNIT: {unit}",
        f"SCHOOL: {meta.default_school}",
        f"CURRICULUM: {meta.curriculum}",
        "GROUNDING_POLICY: Distinguish [EXTRACTED] (explicitly in sources) vs [INFERRED] (multi-hop graph reasoning). Never fabricate out-of-scope facts.",
        "",
        "=== UNIT SOURCE DOCUMENTS ===",
    ]
    if not extracted_docs:
        lines.append("(No physical files found in 01_SOURCES; use curriculum-aligned school standards and flag missing local source refs.)")
    for doc in extracted_docs:
        lines.append(f"\n--- DOC {doc['doc_id']}: {doc['filename']} ({doc['doc_type']}, sha256={doc['sha256'][:12]}) ---")
        lines.append(doc["text"][:MAX_CHARS_PER_DOC])
    return "\n".join(lines)


def render_blueprint_markdown(bp: UnitBlueprint) -> str:
    lines = [
        f"# Unit Blueprint: {bp.subject} - {bp.unit}",
        "",
        f"- Exam Context: `{bp.exam_context}`",
        f"- Sources: {len(bp.source_manifest)}",
        f"- `[EXTRACTED]` Facts: {len(bp.extracted_facts)}",
        f"- God Nodes: {len(bp.god_nodes)} | Communities: {len(bp.communities)} | `[INFERRED]` Bridges: {len(bp.inferred_bridges)}",
        "",
        "## God Nodes",
    ]
    for g in bp.god_nodes:
        lines.append(f"- **{g.node_id} ({g.label})** [deg={g.degree}, community={g.community_id}] -> facts: {', '.join(g.linked_fact_ids)}")
    lines.extend(["", "## [EXTRACTED] Facts"])
    for f in bp.extracted_facts:
        lines.append(f"- `{f.fact_id}`: {f.statement} | 조건-결과: {f.condition_result} _(출처: {f.source_citation})_")
    lines.extend(["", "## [INFERRED] Bridges"])
    for b in bp.inferred_bridges:
        lines.append(f"- `{b.bridge_id}` ({' -> '.join(b.path_nodes)}): {b.trap_or_link_logic} _(근거: {', '.join(b.supporting_fact_ids)})_")
    return "\n".join(lines) + "\n"


def run_stage1(
    cfg: PipelineConfig,
    client: LLMClient,
    *,
    subject: str,
    unit: str,
    run_dir: Path,
    explicit_source_dir: Path | None = None,
) -> tuple[UnitBlueprint, str, str | None, list[Path], list[str]]:
    subj = normalize_subject(subject)
    unit_files, past_exam_files = discover_source_files(cfg, subj, unit, explicit_source_dir)

    extracted_docs: list[dict[str, Any]] = []
    manifest_refs: list[SourceDocRef] = []
    for idx, fpath in enumerate(unit_files, start=1):
        digest = hashlib.sha256(fpath.read_bytes()).hexdigest()
        text, n_pages = extract_text_from_file(fpath)
        doc_type = _classify_doc_type(fpath)
        doc_id = f"DOC-{idx:02d}"
        extracted_docs.append(
            {
                "doc_id": doc_id,
                "filename": fpath.name,
                "doc_type": doc_type,
                "sha256": digest,
                "text": text,
            }
        )
        manifest_refs.append(
            SourceDocRef(
                doc_id=doc_id,
                filename=fpath.name,
                rel_path=str(fpath),
                sha256=digest,
                doc_type=doc_type,  # type: ignore[arg-type]
                page_count=n_pages,
                char_count=len(text),
            )
        )

    prefix = build_deterministic_prefix(cfg, subj, unit, extracted_docs)
    store_files = list(dict.fromkeys([*unit_files, *past_exam_files]))
    cache_file = cfg.runs_root() / ".file_search_stores.json"
    store_name, warnings = client.sync_file_search_store(subj, store_files, cache_file)

    task_prompt = (
        f"[STAGE 1: GRAPHIFY UNIT BLUEPRINT EXTRACTION]\n"
        f"과목: {subj} ({cfg.subject_meta(subj).course}), 단원: {unit}, 교육과정: {cfg.subject_meta(subj).curriculum}.\n"
        "위 원문 문서를 분석하여 다음을 JSON으로 추출하라:\n"
        "1. extracted_facts: 교과서 본문, 학습지, 교사 필기, 예외 조건을 빠짐없이 조건-결과 형태로 정리하고 tag='EXTRACTED'로 지정.\n"
        "2. god_nodes: 출제 빈도가 가장 높은 핵심 중심 개념과 연결된 fact_id.\n"
        "3. communities: 소단원/유형 경계와 2022 개정 고1 범위 한계.\n"
        "4. inferred_bridges: 다단계 추론 연결 경로(path_nodes)와 함정 논리(tag='INFERRED').\n"
        "절대 [EXTRACTED]와 [INFERRED]를 혼동하지 말 것."
    )
    blueprint = client.generate_structured(
        prefix=prefix,
        task_prompt=task_prompt,
        schema_cls=UnitBlueprint,
        thinking_level=cfg.gemini.thinking.stage1_blueprint,
        store_name=store_name,
    )
    if manifest_refs and not blueprint.source_manifest:
        blueprint = blueprint.model_copy(update={"source_manifest": manifest_refs})

    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "source_prefix.txt").write_text(prefix, encoding="utf-8")
    (run_dir / "blueprint.json").write_text(
        blueprint.model_dump_json(indent=2), encoding="utf-8"
    )
    (run_dir / "blueprint_graph.md").write_text(
        render_blueprint_markdown(blueprint), encoding="utf-8"
    )
    return blueprint, prefix, store_name, past_exam_files, warnings
