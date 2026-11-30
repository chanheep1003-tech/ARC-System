"""Configuration loader and Drive/repo path resolver for the 4-stage ARC pipeline."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field, field_validator


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = REPO_ROOT / "arc_pipeline.yaml"
VALID_SUBJECTS = ("KOR", "ENG", "SOC", "SCI", "HIS", "AI")
VALID_MODULES = ("ARC_CORE", "ARC_N", "ARC_FINAL")
MODULE_ALIASES = {
    "core": "ARC_CORE",
    "arc_core": "ARC_CORE",
    "n": "ARC_N",
    "arc_n": "ARC_N",
    "final": "ARC_FINAL",
    "arc_final": "ARC_FINAL",
}


class PathsConfig(BaseModel):
    repo_root: Path
    drive_root: Path
    golden_samples_dir: str = "00_GOLDEN_SAMPLES"
    sources_dir: str = "01_SOURCES"
    outputs_dir: str = "02_OUTPUTS"
    runs_dir: str = "runs"
    legacy_subject_map: dict[str, str] = Field(default_factory=dict)


class SubjectMeta(BaseModel):
    course: str
    default_school: str = "동북고등학교"
    curriculum: str = "2022 개정 교육과정"


class ThinkingConfig(BaseModel):
    stage1_blueprint: Literal["low", "medium", "high", "xhigh"] = "high"
    stage2_generate: Literal["low", "medium", "high", "xhigh"] = "high"
    stage3_blind_solver: Literal["low", "medium", "high", "xhigh"] = "xhigh"
    stage3_adversarial_auditor: Literal["low", "medium", "high", "xhigh"] = "xhigh"


class GeminiConfig(BaseModel):
    model: str = "gemini-4-neon"
    api_mode: Literal["interactions"] = "interactions"
    caching_mode: Literal["implicit_prefix"] = "implicit_prefix"
    thinking: ThinkingConfig = Field(default_factory=ThinkingConfig)
    max_output_tokens: int = Field(default=65536, ge=8192, le=1048576)
    use_temperature: bool = False
    store_isolated_audit: bool = False


class LimitsConfig(BaseModel):
    max_repair_loops: int = Field(default=2, ge=1, le=5)
    core_extracted_coverage_min: float = Field(default=1.0, ge=0.0, le=1.0)
    golden_samples_per_module: int = Field(default=2, ge=0, le=5)


class PipelineConfig(BaseModel):
    version: str = "1.0"
    paths: PathsConfig
    subjects: dict[str, SubjectMeta]
    gemini: GeminiConfig = Field(default_factory=GeminiConfig)
    limits: LimitsConfig = Field(default_factory=LimitsConfig)

    @field_validator("subjects")
    @classmethod
    def _validate_subjects(cls, value: dict[str, SubjectMeta]) -> dict[str, SubjectMeta]:
        normalized = {k.upper(): v for k, v in value.items()}
        missing = [s for s in VALID_SUBJECTS if s not in normalized]
        if missing:
            raise ValueError(f"Missing required subjects in config: {missing}")
        return normalized

    def subject_meta(self, subject: str) -> SubjectMeta:
        code = normalize_subject(subject)
        return self.subjects[code]

    def runs_root(self) -> Path:
        p = Path(self.paths.runs_dir)
        return p if p.is_absolute() else self.paths.repo_root / p

    def golden_samples_dir(self, module: str) -> Path:
        mod = normalize_module(module)
        return self.paths.drive_root / self.paths.golden_samples_dir / mod

    def unit_sources_dir(self, subject: str, unit: str) -> Path:
        subj = normalize_subject(subject)
        return self.paths.drive_root / self.paths.sources_dir / subj / safe_slug(unit)

    def raw_unit_sources_dir(self, subject: str, unit: str) -> Path:
        subj = normalize_subject(subject)
        return self.paths.drive_root / self.paths.sources_dir / subj / unit.strip()

    def legacy_subject_dir(self, subject: str) -> Path | None:
        subj = normalize_subject(subject)
        rel = self.paths.legacy_subject_map.get(subj)
        return (self.paths.drive_root / rel) if rel else None

    def output_dir(self, subject: str) -> Path:
        subj = normalize_subject(subject)
        return self.paths.drive_root / self.paths.outputs_dir / subj


def normalize_subject(subject: str) -> str:
    code = subject.strip().upper()
    aliases = {
        "국어": "KOR",
        "공통국어": "KOR",
        "공통국어2": "KOR",
        "영어": "ENG",
        "공통영어": "ENG",
        "공통영어2": "ENG",
        "사회": "SOC",
        "통합사회": "SOC",
        "통합사회2": "SOC",
        "과학": "SCI",
        "통합과학": "SCI",
        "통합과학2": "SCI",
        "한국사": "HIS",
        "한국사2": "HIS",
        "인공지능": "AI",
        "인공지능기초": "AI",
    }
    code = aliases.get(code, code)
    if code not in VALID_SUBJECTS:
        raise ValueError(f"Unsupported subject {subject!r}; expected one of {VALID_SUBJECTS}")
    return code


def normalize_module(module: str) -> str:
    key = module.strip().lower()
    if key in MODULE_ALIASES:
        return MODULE_ALIASES[key]
    upper = module.strip().upper()
    if upper in VALID_MODULES:
        return upper
    raise ValueError(f"Unsupported module {module!r}; expected one of core, n, final")


def safe_slug(text: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*]+', "_", text.strip())
    cleaned = re.sub(r"\s+", "_", cleaned)
    return cleaned.strip("_") or "unit"


def load_config(path: Path | None = None) -> PipelineConfig:
    cfg_path = path or DEFAULT_CONFIG_PATH
    raw: dict[str, Any] = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    return PipelineConfig.model_validate(raw)
