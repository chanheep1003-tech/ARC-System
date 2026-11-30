"""Gemini 4 Neon Interactions API client, File Search Store sync, and DryRun mock."""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any, Protocol, TypeVar

from dotenv import load_dotenv
from pydantic import BaseModel

from tooling.pipeline.config import PipelineConfig
from tooling.pipeline.schemas import (
    AdversarialAuditBatch,
    AdversarialAuditItem,
    ArcCoreBundle,
    ArcFinalBundle,
    ArcFinalItem,
    ArcNBundle,
    ArcNItem,
    BlindSolveBatch,
    BlindSolveItem,
    Community,
    CoreAuditReport,
    CoreCallout,
    CoreContrast,
    CoreDiscrimination,
    CoreOptionCheck,
    CoreSection,
    CoreTable,
    DistractorAnalysis,
    ExtractedFact,
    FactCoverageItem,
    GodNode,
    InferredBridge,
    MaterialSetSpec,
    MaterialWorkSpec,
    SchoolExamProfile,
    SourceCitation,
    TableSpec,
    UnitBlueprint,
)

T = TypeVar("T", bound=BaseModel)


class MissingApiKeyError(RuntimeError):
    """Raised when GEMINI_API_KEY is missing or empty."""


class LLMClient(Protocol):
    def generate_structured(
        self,
        *,
        prefix: str,
        task_prompt: str,
        schema_cls: type[T],
        thinking_level: str,
        store_name: str | None = None,
        system_instruction: str | None = None,
    ) -> T: ...

    def call_isolated_structured(
        self,
        *,
        prefix: str,
        task_prompt: str,
        schema_cls: type[T],
        thinking_level: str,
        store_name: str | None = None,
        system_instruction: str | None = None,
    ) -> T: ...

    def sync_file_search_store(
        self,
        subject: str,
        files: list[Path],
        cache_file: Path,
    ) -> tuple[str | None, list[str]]: ...


def _strip_json_fences(raw: str) -> str:
    txt = raw.strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```(?:json)?\s*", "", txt)
        txt = re.sub(r"\s*```$", "", txt)
    return txt.strip()


def _extract_interaction_text(interaction: Any) -> str:
    text = getattr(interaction, "output_text", None)
    if text:
        return str(text)
    parts: list[str] = []
    for step in getattr(interaction, "steps", []) or []:
        if getattr(step, "type", None) == "model_output":
            for item in getattr(step, "content", []) or []:
                t = getattr(item, "text", None)
                if t:
                    parts.append(str(t))
    return "\n".join(parts)


class GeminiNeonClient:
    """Interactions API client targeting gemini-4-neon with implicit prefix caching."""

    def __init__(self, cfg: PipelineConfig, env_path: Path | None = None) -> None:
        self.cfg = cfg
        dotenv_path = env_path or (cfg.paths.repo_root / ".env")
        if dotenv_path.is_file():
            load_dotenv(dotenv_path=dotenv_path, override=False)
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise MissingApiKeyError(
                f"GEMINI_API_KEY is not set. Add it to {dotenv_path} or environment variables."
            )
        from google import genai  # local import keeps offline imports light

        self._client = genai.Client(api_key=api_key)

    def _create_structured(
        self,
        *,
        prefix: str,
        task_prompt: str,
        schema_cls: type[T],
        thinking_level: str,
        store_name: str | None,
        system_instruction: str | None,
        store_history: bool,
    ) -> T:
        prompt_input = f"{prefix}\n\n---\n\n{task_prompt}" if prefix else task_prompt
        gen_cfg: dict[str, Any] = {
            "thinking_level": thinking_level,
            "max_output_tokens": self.cfg.gemini.max_output_tokens,
        }
        kwargs: dict[str, Any] = {
            "model": self.cfg.gemini.model,
            "input": prompt_input,
            "response_format": schema_cls.model_json_schema(),
            "generation_config": gen_cfg,
            "store": store_history,
        }
        if system_instruction:
            kwargs["system_instruction"] = system_instruction
        if store_name:
            kwargs["tools"] = [
                {"type": "file_search", "file_search_store_names": [store_name]}
            ]
        # Never pass previous_interaction_id or sampling temperature on Gemini 4 + Thinking.
        interaction = self._client.interactions.create(**kwargs)
        raw = _strip_json_fences(_extract_interaction_text(interaction))
        if not raw:
            raise RuntimeError("Empty response_text returned from Gemini Interactions API")
        return schema_cls.model_validate_json(raw)

    def generate_structured(
        self,
        *,
        prefix: str,
        task_prompt: str,
        schema_cls: type[T],
        thinking_level: str,
        store_name: str | None = None,
        system_instruction: str | None = None,
    ) -> T:
        return self._create_structured(
            prefix=prefix,
            task_prompt=task_prompt,
            schema_cls=schema_cls,
            thinking_level=thinking_level,
            store_name=store_name,
            system_instruction=system_instruction,
            store_history=True,
        )

    def call_isolated_structured(
        self,
        *,
        prefix: str,
        task_prompt: str,
        schema_cls: type[T],
        thinking_level: str,
        store_name: str | None = None,
        system_instruction: str | None = None,
    ) -> T:
        return self._create_structured(
            prefix=prefix,
            task_prompt=task_prompt,
            schema_cls=schema_cls,
            thinking_level=thinking_level,
            store_name=store_name,
            system_instruction=system_instruction,
            store_history=self.cfg.gemini.store_isolated_audit,
        )

    def sync_file_search_store(
        self,
        subject: str,
        files: list[Path],
        cache_file: Path,
    ) -> tuple[str | None, list[str]]:
        warnings: list[str] = []
        cache_data: dict[str, Any] = {}
        if cache_file.is_file():
            try:
                cache_data = json.loads(cache_file.read_text(encoding="utf-8"))
            except Exception:
                cache_data = {}

        subj_entry = cache_data.setdefault(subject, {"store_name": None, "files": {}})
        store_name: str | None = subj_entry.get("store_name")
        if not store_name:
            try:
                store = self._client.file_search_stores.create(
                    config={"display_name": f"arc_store_{subject}"}
                )
                store_name = getattr(store, "name", None)
                subj_entry["store_name"] = store_name
            except Exception as exc:
                warnings.append(f"FileSearchStore creation skipped ({type(exc).__name__}: {exc})")
                return None, warnings

        supported_exts = {".pdf", ".txt", ".md", ".csv", ".json", ".yaml", ".yml"}
        for fpath in files:
            if not fpath.is_file() or fpath.suffix.lower() not in supported_exts:
                continue
            digest = hashlib.sha256(fpath.read_bytes()).hexdigest()
            key = str(fpath)
            if subj_entry["files"].get(key) == digest:
                continue
            try:
                self._client.file_search_stores.upload_to_file_search_store(
                    file=str(fpath),
                    file_search_store_name=store_name,
                    config={"display_name": fpath.name},
                )
                subj_entry["files"][key] = digest
            except Exception as exc:
                warnings.append(f"FileSearch upload skipped for {fpath.name}: {exc}")

        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps(cache_data, ensure_ascii=False, indent=2), encoding="utf-8")
        return store_name, warnings


class DryRunMockClient:
    """Deterministic offline client for --dry-run and E2E testing without API calls."""

    def __init__(self, subject: str = "SCI", unit: str = "산과 염기의 중화 반응", course: str = "통합과학2") -> None:
        self.subject = subject
        self.unit = unit
        self.course = course
        self.calls: list[dict[str, Any]] = []

    def sync_file_search_store(
        self,
        subject: str,
        files: list[Path],
        cache_file: Path,
    ) -> tuple[str | None, list[str]]:
        return f"fileSearchStores/mock_{subject.lower()}", []

    def generate_structured(
        self,
        *,
        prefix: str,
        task_prompt: str,
        schema_cls: type[T],
        thinking_level: str,
        store_name: str | None = None,
        system_instruction: str | None = None,
    ) -> T:
        self.calls.append(
            {
                "mode": "generate",
                "schema": schema_cls.__name__,
                "thinking_level": thinking_level,
                "isolated": False,
                "task_prompt": task_prompt,
            }
        )
        return self._dispatch(schema_cls, task_prompt)  # type: ignore[return-value]

    def call_isolated_structured(
        self,
        *,
        prefix: str,
        task_prompt: str,
        schema_cls: type[T],
        thinking_level: str,
        store_name: str | None = None,
        system_instruction: str | None = None,
    ) -> T:
        self.calls.append(
            {
                "mode": "isolated",
                "schema": schema_cls.__name__,
                "thinking_level": thinking_level,
                "isolated": True,
                "task_prompt": task_prompt,
            }
        )
        return self._dispatch(schema_cls, task_prompt)  # type: ignore[return-value]

    def _dispatch(self, schema_cls: type[BaseModel], task_prompt: str) -> BaseModel:
        if schema_cls is UnitBlueprint:
            return self._blueprint()
        if schema_cls is ArcCoreBundle:
            return self._core_bundle()
        if schema_cls is SchoolExamProfile:
            return self._school_profile()
        if schema_cls is ArcNBundle:
            return self._n_bundle()
        if schema_cls is ArcFinalBundle:
            return self._final_bundle()
        if schema_cls is BlindSolveBatch:
            return self._blind_batch(task_prompt)
        if schema_cls is AdversarialAuditBatch:
            return self._adv_batch(task_prompt)
        if schema_cls is CoreAuditReport:
            return CoreAuditReport(
                verdict="PASS",
                source_grounding_ok=True,
                tag_separation_ok=True,
                curriculum_2022_g1_ok=True,
                defects=[],
            )
        raise ValueError(f"Unsupported mock schema: {schema_cls.__name__}")

    def _blueprint(self) -> UnitBlueprint:
        return UnitBlueprint(
            subject=self.subject,
            unit=self.unit,
            extracted_facts=[
                ExtractedFact(
                    fact_id="F1",
                    statement="산의 수소 이온(H⁺)과 염기의 수산화 이온(OH⁻)은 1:1 개수비로 반응하여 물을 생성한다.",
                    condition_result="일가 산과 일가 염기가 완전히 중화될 때 두 용액 속 H⁺와 OH⁻의 양은 같다.",
                    exception_note="구경꾼 이온은 반응 전후 종류와 수가 변하지 않는다.",
                    source_citation="교과서 본문 · 학교 학습지",
                ),
                ExtractedFact(
                    fact_id="F2",
                    statement="중화 반응이 일어날 때 중화열이 발생하여 혼합 용액의 온도가 높아진다.",
                    condition_result="두 수용액의 총 부피가 같을 때 완전 중화점에서 혼합 용액의 최고 온도가 나타난다.",
                    exception_note="초기 온도와 농도 조건이 다르면 온도 비교 기준이 달라진다.",
                    source_citation="교과서 탐구 실험",
                ),
                ExtractedFact(
                    fact_id="F3",
                    statement="일정량의 묽은 염산(HCl)에 수산화 나트륨(NaOH) 수용액을 가하면 전체 이온 수는 중화점까지 일정하게 유지된다.",
                    condition_result="중화점 이후 과량의 NaOH가 들어가면 전체 이온 수가 비례해 증가한다.",
                    exception_note="1가 산과 1가 염기 기준이며 2가 산·염기에서는 이온 수 기울기가 달라진다.",
                    source_citation="학교 필기 · 양적 관계 그래프",
                ),
                ExtractedFact(
                    fact_id="F4",
                    statement="산의 음이온과 염기의 양이온이 결합하여 생성되는 물질을 염이라고 하며 중화 반응 후 수용액에 녹아 있거나 앙금을 만든다.",
                    condition_result="염화 나트륨은 물에 녹아 이온 상태로 존재하고, 황산 바륨 등은 앙금을 형성한다.",
                    source_citation="교과서 개념 정리",
                ),
            ],
            god_nodes=[
                GodNode(
                    node_id="GN1",
                    label="알짜 이온 반응식과 1:1 반응비",
                    degree=4,
                    community_id="CM1",
                    linked_fact_ids=["F1", "F3"],
                ),
                GodNode(
                    node_id="GN2",
                    label="중화점 판별 지표(온도·지시약·이온 수)",
                    degree=3,
                    community_id="CM1",
                    linked_fact_ids=["F2", "F4"],
                ),
            ],
            communities=[
                Community(
                    community_id="CM1",
                    name=f"{self.unit} 핵심 원리",
                    boundary_scope="2022 개정 교육과정 고1 통합과학2 범위 내 (몰 농도 계산 제외, 개수비 중심)",
                    node_ids=["GN1", "GN2"],
                )
            ],
            inferred_bridges=[
                InferredBridge(
                    bridge_id="BR1",
                    from_node_id="GN1",
                    to_node_id="GN2",
                    path_nodes=["GN1", "이온 수 변화 기울기", "GN2"],
                    trap_or_link_logic="총 부피가 다른 혼합 실험에서는 최고 온도만으로 중화점을 단정하지 않고 단위 부피당 이온 수와 생성된 물 분자 수를 교차 확인해야 한다.",
                    supporting_fact_ids=["F1", "F2", "F3"],
                )
            ],
        )

    def _core_bundle(self) -> ArcCoreBundle:
        return ArcCoreBundle(
            batch_id=f"{self.subject}-CORE-DRYRUN",
            subject=self.subject,
            unit=self.unit,
            course=self.course,
            school_line="동북고등학교 1학년",
            central_question=f"{self.unit}에서 입자 수 보존과 발열 특성은 혼합 용액의 성질을 어떻게 결정하는가?",
            chapter_thesis="H⁺와 OH⁻의 1:1 알짜 이온 반응과 구경꾼 이온 보존을 결합하면 혼합 용액의 액성, 온도, 전체 이온 수 변화를 일관되게 해석할 수 있다.",
            sections=[
                CoreSection(
                    no="01",
                    heading="알짜 이온 반응식과 구경꾼 이온의 보존",
                    prose=(
                        "산과 염기가 만나 물과 염을 생성하는 중화 반응의 핵심은 산의 수소 이온(H⁺)과 "
                        "염기의 수산화 이온(OH⁻)이 1:1 개수비로 결합하여 물 분자(H₂O)를 만드는 과정이다. "
                        "반응에 직접 참여하지 않는 구경꾼 이온은 혼합 전후 총 개수가 변하지 않으므로, "
                        "용액 속 이온 종류별 개수를 추적할 때 가장 먼저 고정 기준점으로 삼아야 한다."
                    ),
                    callouts=[
                        CoreCallout(
                            label="핵심 조건-결과",
                            text="일정한 부피의 HCl(aq)에 NaOH(aq)를 조금씩 넣으면 중화점까지 전체 이온 수는 변하지 않고, 중화점을 지나면서부터 가해 주는 Na⁺와 OH⁻만큼 증가한다.",
                        )
                    ],
                    tables=[
                        CoreTable(
                            headers=["구분", "중화점 이전(산성)", "중화점(중성)", "중화점 이후(염기성)"],
                            rows=[
                                ["존재 이온(HCl+NaOH)", "H⁺, Cl⁻, Na⁺", "Cl⁻, Na⁺", "Cl⁻, Na⁺, OH⁻"],
                                ["BTB 지시약 색", "노란색", "초록색", "파란색"],
                                ["생성 물 분자 수", "가한 OH⁻ 수에 비례", "최대치 도달", "더 이상 증가 안 함"],
                            ],
                            weights=[1.3, 1.2, 1.0, 1.2],
                        )
                    ],
                ),
                CoreSection(
                    no="02",
                    heading="중화점 판별과 염의 생성 조건",
                    prose=(
                        "중화 반응은 항상 열을 방출하는 발열 반응이므로, 생성된 물 분자 수가 많을수록 방출되는 열량이 커진다. "
                        "다만 전체 용액의 부피가 서로 다른 실험을 비교할 때는 단순 온도 최댓값이 아니라 혼합 전후 부피 합 대비 반응한 이온 수를 함께 따져야 한다. "
                        "산의 음이온과 염기의 양이온이 만드는 염은 대부분 수용액에 이온으로 녹아 있으나, 특정 이온 조합에서는 물에 녹지 않는 앙금이 생성된다."
                    ),
                    contrasts=[
                        CoreContrast(
                            left_title="총 부피가 일정한 혼합 실험",
                            left_body="서로 다른 부피비로 섞되 총 부피가 같다면, 최고 온도가 나타나는 지점이 곧 완전 중화점이다.",
                            right_title="한 수용액에 다른 수용액을 적가하는 실험",
                            right_body="총 부피가 계속 커지더라도 중화점까지 생성된 물 분자 수 증가 효과가 커서 중화점에서 온도가 가장 높다.",
                        )
                    ],
                    discriminations=[
                        CoreDiscrimination(
                            title="함정 포인트: 농도가 다른 두 수용액의 부피 비교",
                            body="같은 부피를 섞었을 때 중화점이 나타나지 않는 것은 단위 부피당 이온 수(농도)가 다르기 때문이며, 이온 수 비가 곧 농도 비의 역수가 됨을 구분해야 한다.",
                        )
                    ],
                    option_checks=[
                        CoreOptionCheck(
                            statement="중화 반응 후 혼합 용액의 전체 이온 수는 항상 반응 전보다 감소한다.",
                            why="거짓. HCl에 NaOH를 과량 가하면 중화점 이후 전체 이온 수가 처음보다 증가할 수 있다.",
                        ),
                        CoreOptionCheck(
                            statement="완전 중화점에서는 산에서 유래한 음이온과 염기에서 유래한 양이온의 수가 1가 기준 서로 같다.",
                            why="참. 1가 산과 1가 염기가 완전 중화되면 H⁺ 수와 OH⁻ 수가 같으므로 짝이온인 구경꾼 이온 수도 같다.",
                        ),
                    ],
                ),
            ],
            coverage_trace=[
                FactCoverageItem(fact_id="F1", section_no="01", source_citation="교과서 본문 · 학교 학습지", evidence_tag="EXTRACTED"),
                FactCoverageItem(fact_id="F2", section_no="02", source_citation="교과서 탐구 실험", evidence_tag="EXTRACTED"),
                FactCoverageItem(fact_id="F3", section_no="01", source_citation="학교 필기 · 양적 관계 그래프", evidence_tag="EXTRACTED"),
                FactCoverageItem(fact_id="F4", section_no="02", source_citation="교과서 개념 정리", evidence_tag="EXTRACTED"),
            ],
        )

    def _school_profile(self) -> SchoolExamProfile:
        return SchoolExamProfile(
            school="동북고등학교",
            subject=self.subject,
            analyzed_exams=["2026년 1학기 중간고사 원안지(동북고)", "2026년 2학기 중간고사 원안지(동북고)"],
            stem_form_ratios={
                "CONTENT_UNDERSTANDING": 0.25,
                "EXPERIMENT_ANALYSIS": 0.25,
                "PARTICLE_MODEL": 0.20,
                "QUANTITATIVE_REASONING": 0.15,
                "EXCEPT_INCORRECT": 0.15,
            },
            option_length_stats={"median_chars": 24.0, "max_key_ratio_limit": 1.24},
            stimulus_type_ratios={"EXPERIMENT": 0.4, "TABLE": 0.3, "TEXT_ONLY": 0.3},
            difficulty_curve={"D1": 1, "D2": 4, "D3": 3, "D4": 2, "D5": 0},
            point_distribution={"selected_count": 10, "total_points": 100.0},
        )

    def _build_10_items(self, *, as_final: bool) -> tuple[list[MaterialSetSpec], list[Any]]:
        sets = [
            MaterialSetSpec(
                id="M1",
                prompt="다음은 묽은 염산(HCl)과 수산화 나트륨(NaOH) 수용액의 중화 반응 실험이다. 물음에 답하시오.",
                works=[
                    MaterialWorkSpec(
                        origin="SCHOOL_SOURCE",
                        source_ref="학교 학습지 탐구 실험",
                        paragraphs=[
                            "(가) 같은 온도의 묽은 염산 10mL가 들어 있는 비커에 BTB 용액을 2방울 떨어뜨린다.",
                            "(나) 이 비커에 수산화 나트륨 수용액을 5mL씩 가하면서 각 단계의 온도 변화와 용액의 색 변화를 기록하였다.",
                        ],
                        table=TableSpec(
                            header=["실험 단계", "가한 NaOH 부피(mL)", "혼합 용액의 색", "온도(°C)"],
                            rows=[
                                ["Ⅰ", "0.0", "노란색", "20.0"],
                                ["Ⅱ", "5.0", "노란색", "22.5"],
                                ["Ⅲ", "10.0", "초록색", "25.0"],
                                ["Ⅳ", "15.0", "파란색", "23.8"],
                            ],
                        ),
                    )
                ],
            )
        ]

        specs = [
            # (stem, options, answer, second_best, difficulty, family, balance, steps, imm_elim, set_id, pts, tc)
            (
                "실험 단계 Ⅰ~Ⅳ에서 혼합 용액에 대한 해석으로 옳은 것은?",
                [
                    "Ⅲ에서는 H⁺와 OH⁻가 모두 반응하여 중성이 된다.",
                    "Ⅰ에서 Ⅲ으로 갈수록 물 분자 수가 감소한다.",
                    "Ⅱ의 용액 속에는 OH⁻가 H⁺보다 많이 들어 있다.",
                    "Ⅳ의 용액에 마그네슘 조각을 넣으면 수소 기체가 발생한다.",
                    "Ⅱ와 Ⅳ의 수용액에 페놀프탈레인을 넣으면 모두 붉게 변한다.",
                ],
                1, 2, "D2", "EXPERIMENT_ANALYSIS", "CORE_EXAM_POINT", 1, 2, "M1", 9.0, "SHORT",
            ),
            (
                "실험 단계 Ⅰ~Ⅳ의 이온 수 변화에 대한 설명으로 적절하지 않은 것은?",
                [
                    "Ⅰ에서 Ⅲ까지 용액 속 Cl⁻의 총 개수는 일정하다.",
                    "Ⅲ의 용액에는 두 종류의 이온만 주로 존재한다.",
                    "Ⅰ에서 Ⅲ까지 전체 이온 수의 합은 일정하게 유지된다.",
                    "Ⅱ에서 나트륨 이온 수는 염화 이온 수보다 적다.",
                    "Ⅳ에 NaOH를 더 넣으면 H⁺와 반응해 온도가 오른다.",
                ],
                5, 3, "D3", "EXCEPT_INCORRECT", "CORE_EXAM_POINT", 2, 1, "M1", 10.0, "STANDARD",
            ),
            (
                "위 실험에서 사용한 묽은 염산과 수산화 나트륨 수용액의 농도를 비교한 분석으로 타당한 것은?",
                [
                    "묽은 염산의 단위 부피당 이온 수가 NaOH보다 2배 크다.",
                    "NaOH 수용액 20mL는 묽은 염산 10mL를 중화하는 데 부족하다.",
                    "Ⅲ에서 생성된 염화 나트륨은 물에 녹지 않는 흰색 앙금이다.",
                    "같은 부피에 들어 있는 전체 이온 수는 두 수용액이 서로 같다.",
                    "Ⅳ 이후 NaOH를 더 가해도 Na⁺의 개수는 늘어나지 않는다.",
                ],
                4, 1, "D3", "DATA_INTERPRETATION", "CORE_EXAM_POINT", 2, 1, "M1", 10.0, "STANDARD",
            ),
            (
                "표의 온도 자료와 입자 모형을 연결하여 내린 결론으로 알맞은 것은?",
                [
                    "반응 과정에서 주변으로부터 열을 흡수하여 온도가 올라간다.",
                    "생성된 물 분자 수가 가장 많은 지점이 Ⅲ이므로 온도가 최고이다.",
                    "Ⅳ에서 온도가 내려간 까닭은 물 분자가 다시 분해되기 때문이다.",
                    "Ⅱ에서는 중화 반응이 전혀 일어나지 않아 열이 발생하지 않았다.",
                    "총 부피가 증가했으므로 Ⅳ의 물 분자 수는 Ⅲ보다 적다.",
                ],
                2, 3, "D3" if as_final else "D2", "PARTICLE_MODEL", "CORE_EXAM_POINT", 2 if as_final else 1, 1 if as_final else 2, None, 9.0, "STANDARD" if as_final else "SHORT",
            ),
            (
                "일정량의 HCl 수용액에 KOH 수용액을 조금씩 가할 때 변하지 않는 물리량만을 고른 것은?",
                [
                    "수용액 속 K⁺의 개수",
                    "생성된 H₂O 분자의 총 개수",
                    "수용액 속 Cl⁻의 개수",
                    "혼합 용액의 전체 부피",
                    "수용액 속 OH⁻의 개수",
                ],
                3, 2, "D1", "CONTENT_UNDERSTANDING", "CORE_EXAM_POINT", 1, 2, None, 8.0, "SHORT",
            ),
            (
                "생활 속 중화 반응의 활용 사례를 화학 원리와 바르게 짝지은 것은?",
                [
                    "생선 비린내 제거 — 산성 물질을 염기성으로 산화시킴",
                    "위산 과다 시 제산제 복용 — 염기성 성분으로 H⁺ 제거",
                    "벌에 쏘였을 때 식초 바름 — 강한 산성 독을 더욱 산성화",
                    "산성화된 토양에 석회 가루 뿌림 — 토양의 OH⁻ 농도 감소",
                    "김치의 신맛 줄이기 — 산을 추가해 중화점 이동",
                ],
                2, 4, "D3" if as_final else "D2", "PRINCIPLE_APPLICATION", "CORE_EXAM_POINT", 2 if as_final else 1, 1 if as_final else 2, None, 9.0, "STANDARD" if as_final else "SHORT",
            ),
            (
                "농도가 같은 HCl 수용액과 NaOH 수용액을 부피만 달리하여 섞은 두 실험 (가), (나)에서 반응 후 액성이 다를 때의 설명으로 옳은 것은?",
                [
                    "(가)가 산성이라면 혼합 전 HCl의 부피가 NaOH보다 컸다.",
                    "(나)가 염기성이라면 반응 후 용액 속 Na⁺ 수가 Cl⁻ 수보다 적다.",
                    "혼합 용액의 전체 이온 수는 항상 두 수용액이 같을 때 최대이다.",
                    "두 실험 모두 반응에 참여한 구경꾼 이온의 비율이 1:1이다.",
                    "생성된 물 분자 수는 두 용액 중 부피가 더 큰 쪽에 비례한다.",
                ],
                1, 4, "D3", "CONDITION_CHANGE", "CORE_EXAM_POINT", 2, 1, None, 10.0, "STANDARD",
            ),
            (
                "일가 산 HA와 일가 염기 BOH를 각각 10mL와 20mL 혼합하였더니 용액이 중성이 되었다. HA 20mL와 BOH 10mL를 새로 섞었을 때의 해석으로 옳은 것은?",
                [
                    "혼합 용액에 BTB 용액을 떨어뜨리면 파란색으로 변한다.",
                    "혼합 용액에 존재하는 전체 양이온 수는 B⁺ 수와 같다.",
                    "혼합 용액에서 반응하지 않고 남은 이온은 OH⁻이다.",
                    "혼합 용액 속 B⁺ 수와 A⁻ 수의 비는 1 : 4이다.",
                    "생성된 물 분자 수는 처음 중성 혼합 때의 2배이다.",
                ],
                4, 1, "D4", "QUANTITATIVE_REASONING", "ADVANCED_DISCRIMINATION", 3, 1, None, 12.0, "LONG",
            ),
            (
                "산 H₂X(2가 산) 수용액과 염기 YOH(1가 염기) 수용액이 완전 중화할 때 이온 수 관계에 대한 진술로 옳은 것은?",
                [
                    "H₂X 1단위와 YOH 1단위가 반응하면 중성이 된다.",
                    "반응 전 H₂X 속 전체 이온 수와 완전 중화점의 전체 이온 수는 같다.",
                    "완전 중화점에서 용액 속 Y⁺의 개수는 X²⁻의 개수의 2배이다.",
                    "Y⁺와 X²⁻가 1:1 개수비로 남아 전하량 균형을 이룬다.",
                    "생성되는 물 분자 수는 반응한 X²⁻ 수의 절반과 같다.",
                ],
                3, 2, "D4", "QUANTITATIVE_REASONING", "ADVANCED_DISCRIMINATION", 3, 1, None, 12.0, "STANDARD" if as_final else "LONG",
            ),
            (
                "다음 중 중화 반응에서 '구경꾼 이온의 수는 변하지 않는다'는 원리를 적용하여 잘못 추론한 경우는?",
                [
                    "HCl에 NaOH를 넣어도 Cl⁻ 개수는 처음 상태 그대로 유지된다.",
                    "중화점 이전까지 전체 음이온의 총 개수는 변하지 않는다.",
                    "과량의 NaOH를 넣으면 Na⁺ 개수는 넣은 부피에 비례하여 증가한다.",
                    "수용액의 전기 전도도는 이온의 총량과 종류 변화의 영향을 받는다.",
                    "완전 중화점에서는 산과 염기의 구경꾼 이온이 모두 앙금으로 사라진다.",
                ],
                5, 3, "D4" if as_final else "D3", "CAUSE_EFFECT", "ADVANCED_DISCRIMINATION", 2, 1, None, 11.0, "LONG" if as_final else "STANDARD",
            ),
        ]

        items: list[Any] = []
        traps = [
            "CAUSAL_REVERSAL",
            "SCOPE_EXAGGERATION",
            "CONDITION_OMISSION",
            "CONCEPT_CONFUSION",
            "BOUNDARY_VIOLATION",
        ]
        for i, row in enumerate(specs, start=1):
            stem, opts, ans, sb, diff, fam, bal, steps, imm, sid, pts, tc = row
            compact_stem = re.sub(r"\s+", "", stem)
            is_neg_stem = fam == "EXCEPT_INCORRECT" or any(
                m in compact_stem
                for m in ("적절하지않은", "옳지않은", "바르지않은", "타당하지않은", "일치하지않는", "어긋나는", "맞지않는", "틀린것은", "아닌것은", "잘못된", "부적절한", "위배되는", "관계없는")
            )
            analyses = []
            for oidx in range(1, 6):
                is_c = oidx == ans
                stmt_truth = (not is_c) if is_neg_stem else is_c
                comp = "CORRECT" if is_c else ("STRONG" if oidx == sb or (diff in {"D3", "D4", "D5"} and oidx == ((ans % 5) + 1)) else "MEDIUM")
                analyses.append(
                    DistractorAnalysis(
                        option_index=oidx,
                        is_correct=is_c,
                        trap_type=None if is_c else traps[(oidx + i) % len(traps)],
                        competitiveness=comp,
                        claim=f"item{i}_opt{oidx}",
                        axis="content",
                        statement_truth=stmt_truth,
                        why="교과서 및 학습지 원문 근거에 부합하는 진술이다." if stmt_truth else "조건 또는 이온 보존 원리와 모순된다.",
                        evidence_ref="TABLE" if sid else "SCOPE:TEXTBOOK-NEUTRALIZATION",
                        evidence_tag="EXTRACTED" if oidx != sb else "INFERRED",
                    )
                )
            kwargs: dict[str, Any] = {
                "item_id": f"{self.subject}-{'F' if as_final else 'N'}-{i:02d}",
                "set_id": sid,
                "stem": stem,
                "options": opts,
                "answer": ans,
                "second_best": sb,
                "difficulty": diff,
                "family": fam,
                "balance": bal,
                "reasoning_steps": steps,
                "immediate_elimination": imm,
                "scope_refs": ["TEXTBOOK:통합과학2 중화 반응", "WORKSHEET:학교 학습지"],
                "source_citations": [
                    SourceCitation(
                        source_file="통합과학2 교과서/학교 학습지",
                        location="중화 반응 단원",
                        quote_or_fact="H⁺ + OH⁻ -> H₂O (1:1 반응) 및 구경꾼 이온 보존",
                        evidence_tag="EXTRACTED",
                    )
                ],
                "answer_logic": "알짜 이온 반응식과 구경꾼 이온 보존을 적용해 각 선지의 참·거짓을 판별한다.",
                "distractor_analyses": analyses,
                "evidence_tags_separated": True,
                "source_origin": "PAST_EXAM_VARIATION" if i <= 7 else "AI_ORIGINAL",
                "past_exam_ref": "동북고 기출 변형" if i <= 7 else None,
            }
            if as_final:
                kwargs["points"] = pts
                kwargs["time_class"] = tc
                items.append(ArcFinalItem(**kwargs))
            else:
                items.append(ArcNItem(**kwargs))
        return sets, items

    def _n_bundle(self) -> ArcNBundle:
        sets, items = self._build_10_items(as_final=False)
        return ArcNBundle(
            batch_id=f"{self.subject}-N-DRYRUN",
            subject=self.subject,
            unit=self.unit,
            course=self.course,
            school_line="동북고등학교 1학년",
            scope=f"{self.course} {self.unit}",
            sets=sets,
            items=items,
        )

    def _final_bundle(self) -> ArcFinalBundle:
        sets, items = self._build_10_items(as_final=True)
        return ArcFinalBundle(
            batch_id=f"{self.subject}-FINAL-DRYRUN",
            subject=self.subject,
            unit=self.unit,
            course=self.course,
            school_line="동북고등학교 1학년",
            scope=f"{self.course} {self.unit}",
            profile=self._school_profile(),
            sets=sets,
            items=items,
        )

    def _extract_item_ids(self, task_prompt: str) -> list[str]:
        found = re.findall(r'"item_id"\s*:\s*"([^"]+)"', task_prompt)
        if found:
            return list(dict.fromkeys(found))
        return [f"{self.subject}-N-{i:02d}" for i in range(1, 11)]

    def _blind_batch(self, task_prompt: str) -> BlindSolveBatch:
        ids = self._extract_item_ids(task_prompt)
        is_final = any("-F-" in iid for iid in ids)
        _, items = self._build_10_items(as_final=is_final)
        by_id = {it.item_id: it for it in items}
        out: list[BlindSolveItem] = []
        for idx, iid in enumerate(ids):
            ref = by_id.get(iid) or by_id.get(iid.replace("-F-", "-N-")) or items[idx % len(items)]
            top3 = [ref.answer, ref.second_best, ((ref.answer % 5) + 1)]
            if len(set(top3)) < 3:
                top3 = [ref.answer, ref.second_best, next(x for x in range(1, 6) if x not in {ref.answer, ref.second_best})]
            out.append(
                BlindSolveItem(
                    item_id=iid,
                    derived_answer=ref.answer,
                    first_pass_top3=top3,
                    second_best=ref.second_best,
                    perceived_difficulty=ref.difficulty,
                    flags=[],
                    reasoning_summary="원문 근거와 실험 자료를 바탕으로 독립 풀이하여 유일 정답을 도출함.",
                )
            )
        return BlindSolveBatch(items=out)

    def _adv_batch(self, task_prompt: str) -> AdversarialAuditBatch:
        ids = self._extract_item_ids(task_prompt)
        return AdversarialAuditBatch(
            items=[
                AdversarialAuditItem(
                    item_id=iid,
                    verdict="PASS",
                    math_formula_ok=True,
                    unique_answer_ok=True,
                    ambiguity_ok=True,
                    curriculum_2022_g1_ok=True,
                    source_grounding_ok=True,
                    tag_separation_ok=True,
                    counterexample=None,
                    defects=[],
                )
                for iid in ids
            ]
        )
