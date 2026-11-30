"""Adapters bridging Pydantic pipeline schemas to existing ARC renderers and production gates."""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path
from typing import Any

import yaml

from tooling.pipeline.config import safe_slug
from tooling.pipeline.schemas import (
    ArcCoreBundle,
    ArcFinalBundle,
    ArcNBundle,
    BlindSolveItem,
)


KST = dt.timezone(dt.timedelta(hours=9))
ITEM_LOCAL_REF = re.compile(r"^(?:STEM|VIEW|PASSAGE|TABLE|FIGURE|OPTION[1-5]|SCOPE:\S+|(?:W\d+\.)?(?:P\d+S\d+|L\d+))$")


def _normalize_ev_ref(ref: str) -> str:
    cleaned = ref.strip()
    if ITEM_LOCAL_REF.fullmatch(cleaned):
        return cleaned
    return f"SCOPE:{safe_slug(cleaned)[:48]}"


def core_bundle_to_renderer_dict(core: ArcCoreBundle) -> dict[str, Any]:
    """Convert ArcCoreBundle into the dict schema expected by core_renderer.render_core()."""
    sections_out: list[dict[str, Any]] = []
    for sec in core.sections:
        sections_out.append(
            {
                "no": sec.no,
                "heading": sec.heading,
                "prose": sec.prose,
                "callouts": [c.model_dump() for c in sec.callouts],
                "tables": [t.model_dump() for t in sec.tables],
                "contrasts": [ct.model_dump() for ct in sec.contrasts],
                "discriminations": [d.model_dump() for d in sec.discriminations],
                "option_checks": [chk.model_dump() for chk in sec.option_checks],
            }
        )

    return {
        "batch_id": core.batch_id,
        "set_label": "ARC CORE",
        "course": core.course,
        "cover_subtitle": core.unit,
        "scope": core.unit,
        "school_line": core.school_line,
        "units": [
            {
                "unit_kicker": f"{core.subject} CORE  ·  01",
                "title": f"{core.unit} — {core.central_question}",
                "sections": sections_out,
            }
        ],
    }


def problem_bundle_to_production_files(
    bundle: ArcNBundle | ArcFinalBundle,
    blind_items: dict[str, BlindSolveItem],
    out_dir: Path,
) -> tuple[Path, Path]:
    """Write items.yaml and blind_review.yaml compatible with production_pipeline & kor_renderer."""
    is_final = isinstance(bundle, ArcFinalBundle)
    product_mode = "ARC_FINAL" if is_final else "ARC_N"
    now_iso = dt.datetime.now(KST).isoformat(timespec="seconds")

    sets_out: list[dict[str, Any]] = []
    for st in bundle.sets:
        works_out = []
        for w in st.works:
            mat: dict[str, Any] = {
                "origin": w.origin,
                "paragraphs": list(w.paragraphs),
            }
            if w.title:
                mat["title"] = w.title
            if w.source_ref:
                mat["source_ref"] = w.source_ref
            if w.table:
                mat["table"] = w.table.model_dump(exclude_none=True)
            works_out.append({"label": w.label, "material": mat})
        sets_out.append({"id": st.id, "prompt": st.prompt, "works": works_out})

    items_out: list[dict[str, Any]] = []
    blind_out: list[dict[str, Any]] = []
    for it in bundle.items:
        judgments = []
        for d in sorted(it.distractor_analyses, key=lambda row: row.option_index):
            judgments.append(
                {
                    "axis": d.axis,
                    "c": d.competitiveness,
                    "claim": d.claim,
                    "ev": [_normalize_ev_ref(d.evidence_ref)],
                    "v": bool(d.statement_truth),
                    "why": d.why,
                }
            )
        row: dict[str, Any] = {
            "item_id": it.item_id,
            "set": it.set_id,
            "format": "MCQ",
            "stem": it.stem,
            "passage": list(it.passage),
            "options": list(it.options),
            "answer": int(it.answer),
            "second_best": int(it.second_best),
            "difficulty": it.difficulty,
            "family": it.family,
            "balance": it.balance,
            "reasoning_steps": int(it.reasoning_steps),
            "immediate_elimination": int(it.immediate_elimination),
            "transfer": it.difficulty in {"D4", "D5"},
            "scope_refs": list(it.scope_refs),
            "judgments": judgments,
        }
        if it.view:
            row["view"] = list(it.view)
        if it.table:
            row["table"] = it.table.model_dump(exclude_none=True)
        if hasattr(it, "points"):
            row["points"] = float(it.points)
            row["expected_time_class"] = it.time_class
        items_out.append(row)

        b = blind_items[it.item_id]
        blind_out.append(
            {
                "item_id": it.item_id,
                "answer": int(b.derived_answer),
                "first_pass_top3": [int(x) for x in b.first_pass_top3],
                "second_best": int(b.second_best),
                "difficulty": b.perceived_difficulty,
                "confidence": "HIGH",
                "flags": list(b.flags),
            }
        )

    items_doc: dict[str, Any] = {
        "batch_id": bundle.batch_id,
        "product_mode": product_mode,
        "subject": bundle.subject,
        "generator": "GEMINI",
        "set_label": "ARC FINAL" if is_final else "ARC N°",
        "course": bundle.course,
        "cover_subtitle": bundle.unit,
        "school_line": bundle.school_line,
        "created_at": now_iso,
        "scope": bundle.scope,
        "scope_refs": [f"UNIT:{bundle.unit}"],
        "sets": sets_out,
        "items": items_out,
    }
    if bundle.exam_context:
        items_doc["exam_context"] = bundle.exam_context

    blind_doc: dict[str, Any] = {
        "review_id": f"{bundle.batch_id}-BLIND",
        "reviewer": "GEMINI-4-NEON-ISOLATED-XHIGH",
        "rounds": 1,
        "excluded_inputs": ["ANSWER_KEY", "PASS_A", "AUTHOR_INTENT", "TARGET_DIFFICULTY"],
        "items": blind_out,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    items_path = out_dir / "items.yaml"
    blind_path = out_dir / "blind_review.yaml"
    items_path.write_text(yaml.safe_dump(items_doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    blind_path.write_text(yaml.safe_dump(blind_doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return items_path, blind_path
