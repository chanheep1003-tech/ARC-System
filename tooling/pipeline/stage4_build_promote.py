"""Stage 4: TDD/gate validation, PDF typesetting via existing renderers, and VERIFIED promotion."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import shutil
from pathlib import Path
from typing import Any

import yaml

from tooling.pipeline.adapters import (
    core_bundle_to_renderer_dict,
    problem_bundle_to_production_files,
)
from tooling.pipeline.config import PipelineConfig, REPO_ROOT
from tooling.pipeline.schemas import (
    AdversarialAuditItem,
    ArcCoreBundle,
    ArcFinalBundle,
    ArcNBundle,
    BatchAuditSummary,
    BlindSolveItem,
    CoreAuditReport,
    UnitBlueprint,
)


KST = dt.timezone(dt.timedelta(hours=9))


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


core_renderer = _load("arc_stage4_core_renderer", "tooling/typeset/core_renderer.py")
kor_renderer = _load("arc_stage4_kor_renderer", "tooling/typeset/kor_renderer.py")
pdf_preflight = _load("arc_stage4_pdf_preflight", "tooling/pdf_qc/pdf_preflight.py")
prod_pipe = _load("arc_stage4_production_pipeline", "tooling/production/production_pipeline.py")
content_gate = _load("arc_stage4_content_qa", "tooling/content_qa/content_qa_gate.py")
final_gate = _load("arc_stage4_final_gate", "tooling/final/final_quality_gate.py")


def build_and_verify_core(
    cfg: PipelineConfig,
    *,
    core: ArcCoreBundle,
    blueprint: UnitBlueprint,
    core_audit: CoreAuditReport,
    run_dir: Path,
) -> dict[str, Any]:
    missing = core.validate_extracted_coverage(blueprint)
    if missing or core_audit.verdict != "PASS":
        return {
            "module": "ARC_CORE",
            "status": "FAILED_GATE",
            "missing_extracted_facts": missing,
            "audit_verdict": core_audit.verdict,
            "pdf": None,
            "preflight": None,
        }

    out_pdf = run_dir / f"{core.batch_id}_ARC_CORE.pdf"
    render_dict = core_bundle_to_renderer_dict(core)
    render_res = core_renderer.render_core(render_dict, out_pdf)
    preflight = pdf_preflight.analyze_pdf(out_pdf, product="ARC_CORE")
    (run_dir / "preflight_arc_core.json").write_text(
        json.dumps(preflight, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    status = "VERIFIED" if render_res.get("status") == "PASS" and preflight.get("status") != "FAIL" else "FAILED_PDF_QC"
    return {
        "module": "ARC_CORE",
        "status": status,
        "pages": render_res.get("pages"),
        "pdf": str(out_pdf),
        "preflight_status": preflight.get("status"),
        "fail_count": preflight.get("fail_count"),
        "warn_count": preflight.get("warn_count"),
    }


def build_and_verify_problem_module(
    cfg: PipelineConfig,
    *,
    module: str,
    bundle: ArcNBundle | ArcFinalBundle,
    blind_items: dict[str, BlindSolveItem],
    adv_items: dict[str, AdversarialAuditItem],
    audit_summary: BatchAuditSummary,
    run_dir: Path,
) -> dict[str, Any]:
    if not bundle.items:
        return {
            "module": module,
            "status": "FAILED_EMPTY",
            "pdf": None,
            "preflight_status": "NOT_RUN",
        }

    bundle_dir = run_dir / f"bundle_{module.lower()}"
    items_path, blind_path = problem_bundle_to_production_files(bundle, blind_items, bundle_dir)

    raw_bundle = yaml.safe_load(items_path.read_text(encoding="utf-8"))
    norm_bundle = prod_pipe.normalize(raw_bundle)
    blind_data = yaml.safe_load(blind_path.read_text(encoding="utf-8"))
    sources = prod_pipe.load_sources(norm_bundle["sets"], norm_bundle["subject"])
    text = prod_pipe.manuscript(norm_bundle, sources)
    (bundle_dir / "student_manuscript.md").write_text(text, encoding="utf-8")

    metrics = prod_pipe.measure(norm_bundle, sources, blind_data, text)
    findings = metrics["findings"]
    qa = prod_pipe.qa_evidence(norm_bundle, sources, blind_data, text, findings)
    qa_result = content_gate.analyze(qa)
    (bundle_dir / "qa_evidence.yaml").write_text(
        yaml.safe_dump(qa, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    final_result = None
    if module == "ARC_FINAL":
        payload = prod_pipe.final_profile(norm_bundle, blind_data)
        payload["difficulty_anchor_required"] = False
        final_result = final_gate.analyze(payload)

    pdf_path = run_dir / f"{bundle.batch_id}_{module}.pdf"
    key_path = run_dir / f"{bundle.batch_id}_{module}_ANSWER_KEY.pdf" if module == "ARC_FINAL" else None
    sol_path = run_dir / f"{bundle.batch_id}_{module}_SOLUTIONS.pdf"

    render_res = kor_renderer.render(
        norm_bundle,
        sources,
        prod_pipe.numbering(norm_bundle),
        prod_pipe.set_header,
        pdf_path,
        key_pdf=key_path,
        solutions_pdf=sol_path,
    )
    preflight = pdf_preflight.analyze_pdf(
        pdf_path,
        product=module,
        expected_item_count=len(bundle.items) if module == "ARC_N" else None,
    )
    (run_dir / f"preflight_{module.lower()}.json").write_text(
        json.dumps(preflight, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    hard_findings = [f for f in findings if f.get("severity") == "FAIL"]
    gates_ok = (
        not hard_findings
        and qa_result.get("status") == "PASS"
        and render_res.get("status") == "PASS"
        and preflight.get("status") != "FAIL"
        and (
            final_result is None
            or (
                final_result.get("FINAL_ITEM_QUALITY") == "PASS"
                and final_result.get("FINAL_DIFFICULTY") == "PASS"
            )
        )
    )
    status = "VERIFIED" if gates_ok else "FAILED_GATE"
    report = {
        "module": module,
        "status": status,
        "item_count": len(bundle.items),
        "rejected_count": len(audit_summary.rejected_ids),
        "rejected_ids": audit_summary.rejected_ids,
        "pages": render_res.get("pages"),
        "pdf": str(pdf_path),
        "answer_key_pdf": str(key_path) if key_path else None,
        "solutions_pdf": str(sol_path),
        "preflight_status": preflight.get("status"),
        "qa_status": qa_result.get("status"),
        "hard_findings": hard_findings,
        "final_quality": final_result,
    }
    (run_dir / f"gate_report_{module.lower()}.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report


def promote_verified_outputs(
    cfg: PipelineConfig,
    *,
    subject: str,
    unit: str,
    batch_id: str,
    module_reports: list[dict[str, Any]],
    run_dir: Path,
    staging_only: bool = False,
    progress_path: Path | None = None,
    run_log_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Promote VERIFIED PDFs & audit JSONs to DRIVE_ROOT/02_OUTPUTS/<SUBJECT>/ and update PROGRESS.md."""
    promoted: list[dict[str, Any]] = []
    drive_out = cfg.output_dir(subject)
    if not staging_only:
        drive_out.mkdir(parents=True, exist_ok=True)

    for rep in module_reports:
        mod = rep["module"]
        if rep.get("status") != "VERIFIED" or not rep.get("pdf"):
            promoted.append({**rep, "promoted_pdf": None})
            continue
        src_pdf = Path(rep["pdf"])
        dest_pdf = src_pdf
        if not staging_only:
            dest_pdf = drive_out / f"{batch_id}_{mod}_VERIFIED.pdf"
            shutil.copy2(src_pdf, dest_pdf)
            for extra_key in ("answer_key_pdf", "solutions_pdf"):
                extra = rep.get(extra_key)
                if extra and Path(extra).is_file():
                    suffix = "_ANSWER_KEY" if extra_key == "answer_key_pdf" else "_SOLUTIONS"
                    shutil.copy2(Path(extra), drive_out / f"{batch_id}_{mod}{suffix}_VERIFIED.pdf")
            audit_json = run_dir / f"audit_{mod.lower()}.json"
            if audit_json.is_file():
                shutil.copy2(audit_json, drive_out / f"{batch_id}_{mod}_AUDIT_REPORT.json")
        promoted.append({**rep, "promoted_pdf": str(dest_pdf)})

    _update_progress_md(
        progress_path or (cfg.paths.repo_root / "PROGRESS.md"),
        subject=subject,
        unit=unit,
        batch_id=batch_id,
        module_reports=promoted,
        staging_only=staging_only,
    )
    if run_log_path is not None:
        _append_run_log(run_log_path, subject=subject, unit=unit, batch_id=batch_id, module_reports=promoted)
    return promoted


def _update_progress_md(
    progress_file: Path,
    *,
    subject: str,
    unit: str,
    batch_id: str,
    module_reports: list[dict[str, Any]],
    staging_only: bool,
) -> None:
    header = "# ARC-System Pipeline Progress\n\n| Updated (KST) | Batch ID | Subject | Unit | Module | Status | Items / Pages | Output PDF |\n|---|---|---|---|---|---|---|---|\n"
    rows: dict[tuple[str, str, str], str] = {}
    if progress_file.is_file():
        for line in progress_file.read_text(encoding="utf-8").splitlines():
            if not line.startswith("|") or line.startswith("| Updated") or line.startswith("|---"):
                continue
            parts = [p.strip() for p in line.strip("|").split("|")]
            if len(parts) >= 8:
                rows[(parts[2], parts[3], parts[4])] = line

    now_str = dt.datetime.now(KST).strftime("%Y-%m-%d %H:%M")
    for rep in module_reports:
        mod = rep["module"]
        status = rep["status"]
        if staging_only and status == "VERIFIED":
            status = "VERIFIED (STAGING)"
        info = f"{rep.get('item_count', '-') } items (rej {rep.get('rejected_count', 0)}) / {rep.get('pages', '-')}p"
        out_path = rep.get("promoted_pdf") or rep.get("pdf") or "-"
        rows[(subject, unit, mod)] = (
            f"| {now_str} | `{batch_id}` | {subject} | {unit} | {mod} | **{status}** | {info} | `{out_path}` |"
        )

    body = "\n".join(rows[k] for k in sorted(rows)) + "\n"
    progress_file.write_text(header + body, encoding="utf-8")


def _append_run_log(
    log_path: Path,
    *,
    subject: str,
    unit: str,
    batch_id: str,
    module_reports: list[dict[str, Any]],
) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": dt.datetime.now(KST).isoformat(timespec="seconds"),
        "batch_id": batch_id,
        "subject": subject,
        "unit": unit,
        "modules": [
            {
                "module": r["module"],
                "status": r["status"],
                "pdf": r.get("promoted_pdf") or r.get("pdf"),
                "rejected_ids": r.get("rejected_ids", []),
            }
            for r in module_reports
        ],
    }
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
