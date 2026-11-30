"""End-to-end adapter, PDF typesetting, preflight, and promotion tests."""
from __future__ import annotations

from pathlib import Path

from run_arc import run_pipeline
from tooling.pipeline.config import DEFAULT_CONFIG_PATH, load_config
from tooling.pipeline.gemini_client import DryRunMockClient


def test_full_4stage_dry_run_builds_verified_pdfs_and_updates_progress(tmp_path: Path):
    base_cfg = load_config(DEFAULT_CONFIG_PATH)
    drive_tmp = tmp_path / "drive"
    src_dir = drive_tmp / "01_SOURCES" / "SCI" / "산과_염기의_중화_반응"
    src_dir.mkdir(parents=True, exist_ok=True)
    (src_dir / "교과서_요약.txt").write_text(
        "산의 H+와 염기의 OH-가 1:1 몰비로 반응하여 물과 염을 생성하며 중화열이 발생한다.",
        encoding="utf-8",
    )
    (drive_tmp / "00_GOLDEN_SAMPLES" / "ARC_CORE").mkdir(parents=True, exist_ok=True)
    (drive_tmp / "00_GOLDEN_SAMPLES" / "ARC_N").mkdir(parents=True, exist_ok=True)
    (drive_tmp / "00_GOLDEN_SAMPLES" / "ARC_FINAL").mkdir(parents=True, exist_ok=True)

    cfg = base_cfg.model_copy(
        update={
            "paths": base_cfg.paths.model_copy(
                update={
                    "drive_root": drive_tmp,
                    "runs_dir": str(tmp_path / "runs"),
                }
            )
        }
    )

    progress_md = tmp_path / "PROGRESS.md"
    run_log = tmp_path / "RUN_LOG.jsonl"
    client = DryRunMockClient(subject="SCI", unit="산과 염기의 중화 반응", course="통합과학2")

    summary = run_pipeline(
        cfg,
        subject="SCI",
        unit="산과 염기의 중화 반응",
        modules=["core", "n", "final"],
        client=client,
        staging_only=False,
        progress_path=progress_md,
        run_log_path=run_log,
    )

    assert summary["all_verified"] is True, summary
    for mod_rep in summary["modules"]:
        assert mod_rep["status"] == "VERIFIED", mod_rep
        assert mod_rep["preflight_status"] != "FAIL", mod_rep
        assert Path(mod_rep["promoted_pdf"]).is_file()

    out_dir = drive_tmp / "02_OUTPUTS" / "SCI"
    assert len(list(out_dir.glob("*_ARC_CORE_VERIFIED.pdf"))) == 1
    assert len(list(out_dir.glob("*_ARC_N_VERIFIED.pdf"))) == 1
    assert len(list(out_dir.glob("*_ARC_FINAL_VERIFIED.pdf"))) == 1
    assert len(list(out_dir.glob("*_ARC_FINAL_ANSWER_KEY_VERIFIED.pdf"))) == 1

    assert progress_md.is_file()
    progress_txt = progress_md.read_text(encoding="utf-8")
    assert "ARC_CORE" in progress_txt
    assert "ARC_N" in progress_txt
    assert "ARC_FINAL" in progress_txt
    assert run_log.is_file()
