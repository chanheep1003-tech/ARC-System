#!/usr/bin/env python3
"""Single-trigger CLI for the 4-stage ARC-System local pipeline.

Usage:
  python run_arc.py --check-env
  python run_arc.py --subject SCI --unit "산과 염기의 중화 반응" --modules core,n,final
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from tooling.pipeline.config import (
    DEFAULT_CONFIG_PATH,
    PipelineConfig,
    load_config,
    normalize_module,
    normalize_subject,
    safe_slug,
)
from tooling.pipeline.gemini_client import DryRunMockClient, GeminiNeonClient, LLMClient, MissingApiKeyError
from tooling.pipeline.stage1_sync_graph import run_stage1
from tooling.pipeline.stage2_generate import (
    extract_school_profile,
    generate_core,
    generate_final,
    generate_n,
)
from tooling.pipeline.stage3_audit import audit_core_bundle, audit_problem_bundle
from tooling.pipeline.stage4_build_promote import (
    build_and_verify_core,
    build_and_verify_problem_module,
    promote_verified_outputs,
)


KST = dt.timezone(dt.timedelta(hours=9))


def check_environment(cfg: PipelineConfig) -> int:
    dotenv_path = cfg.paths.repo_root / ".env"
    if dotenv_path.is_file():
        load_dotenv(dotenv_path=dotenv_path, override=False)

    checks: list[tuple[str, str, str]] = []
    for pkg in ("google.genai", "pydantic", "yaml", "fitz", "cv2", "pytest", "dotenv"):
        try:
            __import__(pkg)
            checks.append((f"python:{pkg}", "OK", "installed"))
        except Exception as exc:
            checks.append((f"python:{pkg}", "MISS", type(exc).__name__))

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    checks.append(("env:GEMINI_API_KEY", "OK" if api_key else "MISSING", f"len={len(api_key)}" if api_key else f"set in {dotenv_path}"))
    checks.append(("path:drive_root", "OK" if cfg.paths.drive_root.is_dir() else "MISSING", str(cfg.paths.drive_root)))
    for label, p in (
        ("drive:00_GOLDEN_SAMPLES", cfg.paths.drive_root / cfg.paths.golden_samples_dir),
        ("drive:01_SOURCES", cfg.paths.drive_root / cfg.paths.sources_dir),
        ("drive:02_OUTPUTS", cfg.paths.drive_root / cfg.paths.outputs_dir),
    ):
        checks.append((label, "OK" if p.is_dir() else "MISSING", str(p)))

    print("| Check | Status | Detail |")
    print("|---|---|---|")
    for name, st, detail in checks:
        print(f"| {name} | {st} | {detail} |")
    missing = [c for c in checks if c[1] != "OK"]
    return 1 if missing else 0


def run_pipeline(
    cfg: PipelineConfig,
    *,
    subject: str,
    unit: str,
    modules: list[str],
    client: LLMClient | None = None,
    explicit_source_dir: Path | None = None,
    staging_only: bool = False,
    dry_run: bool = False,
    item_count: int = 10,
    progress_path: Path | None = None,
    run_log_path: Path | None = None,
) -> dict[str, Any]:
    subj = normalize_subject(subject)
    norm_modules = [normalize_module(m) for m in modules]
    ts = dt.datetime.now(KST).strftime("%Y%m%d_%H%M%S")
    batch_id = f"ARC_{subj}_{safe_slug(unit)[:16]}_{ts}"
    run_dir = cfg.runs_root() / batch_id
    run_dir.mkdir(parents=True, exist_ok=True)

    if client is None:
        if dry_run:
            client = DryRunMockClient(subject=subj, unit=unit, course=cfg.subject_meta(subj).course)
        else:
            client = GeminiNeonClient(cfg)

    blueprint, prefix, store_name, past_exam_files, warnings = run_stage1(
        cfg,
        client,
        subject=subj,
        unit=unit,
        run_dir=run_dir,
        explicit_source_dir=explicit_source_dir,
    )

    module_reports: list[dict[str, Any]] = []
    school_profile = None

    for mod in norm_modules:
        if mod == "ARC_CORE":
            core = generate_core(
                cfg,
                client,
                blueprint=blueprint,
                prefix=prefix,
                store_name=store_name,
                batch_id=f"{batch_id}_CORE",
                run_dir=run_dir,
            )
            core, core_audit = audit_core_bundle(
                cfg,
                client,
                core=core,
                blueprint=blueprint,
                prefix=prefix,
                store_name=store_name,
                run_dir=run_dir,
            )
            rep = build_and_verify_core(
                cfg,
                core=core,
                blueprint=blueprint,
                core_audit=core_audit,
                run_dir=run_dir,
            )
            module_reports.append(rep)

        elif mod == "ARC_N":
            n_bundle = generate_n(
                cfg,
                client,
                blueprint=blueprint,
                prefix=prefix,
                store_name=store_name,
                batch_id=f"{batch_id}_N",
                run_dir=run_dir,
                item_count=item_count,
            )
            n_bundle, blind_map, adv_map, summary = audit_problem_bundle(
                cfg,
                client,
                module="ARC_N",
                bundle=n_bundle,
                blueprint=blueprint,
                prefix=prefix,
                store_name=store_name,
                run_dir=run_dir,
            )
            rep = build_and_verify_problem_module(
                cfg,
                module="ARC_N",
                bundle=n_bundle,
                blind_items=blind_map,
                adv_items=adv_map,
                audit_summary=summary,
                run_dir=run_dir,
            )
            module_reports.append(rep)

        elif mod == "ARC_FINAL":
            if school_profile is None:
                school_profile = extract_school_profile(
                    cfg,
                    client,
                    subject=subj,
                    prefix=prefix,
                    store_name=store_name,
                    past_exam_files=past_exam_files,
                    run_dir=run_dir,
                )
            f_bundle = generate_final(
                cfg,
                client,
                blueprint=blueprint,
                profile=school_profile,
                prefix=prefix,
                store_name=store_name,
                batch_id=f"{batch_id}_FINAL",
                run_dir=run_dir,
                item_count=item_count,
            )
            f_bundle, blind_map, adv_map, summary = audit_problem_bundle(
                cfg,
                client,
                module="ARC_FINAL",
                bundle=f_bundle,
                blueprint=blueprint,
                prefix=prefix,
                store_name=store_name,
                run_dir=run_dir,
            )
            rep = build_and_verify_problem_module(
                cfg,
                module="ARC_FINAL",
                bundle=f_bundle,
                blind_items=blind_map,
                adv_items=adv_map,
                audit_summary=summary,
                run_dir=run_dir,
            )
            module_reports.append(rep)

    promoted = promote_verified_outputs(
        cfg,
        subject=subj,
        unit=unit,
        batch_id=batch_id,
        module_reports=module_reports,
        run_dir=run_dir,
        staging_only=staging_only,
        progress_path=progress_path,
        run_log_path=run_log_path,
    )
    summary_out = {
        "batch_id": batch_id,
        "subject": subj,
        "unit": unit,
        "run_dir": str(run_dir),
        "store_name": store_name,
        "warnings": warnings,
        "modules": promoted,
        "all_verified": all(m.get("status") == "VERIFIED" for m in promoted),
    }
    (run_dir / "pipeline_summary.json").write_text(
        json.dumps(summary_out, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return summary_out


def main() -> int:
    parser = argparse.ArgumentParser(description="ARC-System 4-Stage Local Pipeline CLI")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--check-env", action="store_true", help="Check dependencies, Drive folders, and GEMINI_API_KEY")
    parser.add_argument("--subject", help="Subject code or Korean name (KOR, ENG, SOC, SCI, HIS, AI)")
    parser.add_argument("--unit", help="Target unit/chapter name")
    parser.add_argument("--modules", default="core,n,final", help="Comma-separated modules: core,n,final")
    parser.add_argument("--source-dir", type=Path, help="Optional explicit directory containing unit source files")
    parser.add_argument("--item-count", type=int, default=10, help="Target item count for N/FINAL")
    parser.add_argument("--staging-only", action="store_true", help="Do not copy VERIFIED PDFs to Google Drive")
    parser.add_argument("--dry-run", action="store_true", help="Use deterministic offline DryRunMockClient")
    args = parser.parse_args()

    cfg = load_config(args.config)
    if args.check_env:
        return check_environment(cfg)

    if not args.subject or not args.unit:
        parser.error("--subject and --unit are required unless --check-env is passed")

    mods = [m.strip() for m in args.modules.split(",") if m.strip()]
    try:
        result = run_pipeline(
            cfg,
            subject=args.subject,
            unit=args.unit,
            modules=mods,
            explicit_source_dir=args.source_dir,
            staging_only=args.staging_only,
            dry_run=args.dry_run,
            item_count=args.item_count,
            run_log_path=None if args.dry_run else (cfg.paths.repo_root / "ops" / "RUN_LOG.jsonl"),
        )
    except MissingApiKeyError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["all_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
