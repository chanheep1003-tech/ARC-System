"""TDD tests for PipelineConfig and Pydantic v2 schemas."""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from tooling.pipeline.config import DEFAULT_CONFIG_PATH, load_config, normalize_module, normalize_subject
from tooling.pipeline.schemas import (
    AdversarialAuditItem,
    ArcCoreBundle,
    ArcNBundle,
    ArcNItem,
    CoreSection,
    DistractorAnalysis,
    ExtractedFact,
    FactCoverageItem,
    GodNode,
    Community,
    SourceCitation,
    UnitBlueprint,
)


def _sample_blueprint() -> UnitBlueprint:
    return UnitBlueprint(
        subject="SCI",
        unit="산과 염기의 중화 반응",
        extracted_facts=[
            ExtractedFact(
                fact_id="F1",
                statement="산의 H+와 염기의 OH-가 1:1 몰비로 반응하여 물을 생성한다.",
                condition_result="일가 산과 일가 염기 반응 시 중화점에서 H+와 OH-가 모두 소모된다.",
                source_citation="교과서 p.144",
            ),
            ExtractedFact(
                fact_id="F2",
                statement="중화 반응은 열을 방출하는 발열 반응이다.",
                condition_result="완전 중화점에서 혼합 용액의 온도가 가장 높다.",
                source_citation="학교 학습지 #2",
            ),
        ],
        god_nodes=[
            GodNode(node_id="N1", label="중화 반응 알짜 이온 반응식", degree=3, community_id="C1", linked_fact_ids=["F1", "F2"])
        ],
        communities=[
            Community(community_id="C1", name="중화 반응의 양적 관계", boundary_scope="2022 개정 통합과학2", node_ids=["N1"])
        ],
    )


def _sample_item(**overrides) -> dict:
    analyses = []
    traps = [None, "CAUSAL_REVERSAL", "SCOPE_EXAGGERATION", "CONDITION_OMISSION", "CONCEPT_CONFUSION"]
    for idx in range(1, 6):
        is_c = idx == 1
        analyses.append(
            DistractorAnalysis(
                option_index=idx,
                is_correct=is_c,
                trap_type=traps[idx - 1],
                competitiveness="CORRECT" if is_c else ("STRONG" if idx == 2 else "MEDIUM"),
                claim=f"claim_{idx}",
                axis="content",
                statement_truth=is_c,
                why=f"해설 {idx}",
                evidence_ref="SCOPE:TEXTBOOK-P144",
                evidence_tag="EXTRACTED",
            )
        )
    base = {
        "item_id": "SCI-N-01",
        "stem": "묽은 염산과 수산화 나트륨 수용액의 중화 반응에 대한 설명으로 옳은 것은?",
        "options": [
            "수소 이온과 수산화 이온이 1:1로 반응한다.",
            "구경꾼 이온이 물 생성에 참여한다.",
            "중화 반응은 흡열 반응이다.",
            "중화점에서는 항상 산성을 띤다.",
            "염의 양이온은 산에서 온다.",
        ],
        "answer": 1,
        "second_best": 2,
        "difficulty": "D2",
        "family": "CONTENT_UNDERSTANDING",
        "balance": "CORE_EXAM_POINT",
        "reasoning_steps": 1,
        "immediate_elimination": 2,
        "scope_refs": ["TEXTBOOK:p.144"],
        "source_citations": [
            SourceCitation(source_file="교과서", location="p.144", quote_or_fact="H+ + OH- -> H2O", evidence_tag="EXTRACTED")
        ],
        "answer_logic": "알짜 이온 반응식에 의해 H+와 OH-가 1:1로 반응한다.",
        "distractor_analyses": analyses,
        "evidence_tags_separated": True,
    }
    base.update(overrides)
    return base


def test_config_loads_and_resolves_paths():
    cfg = load_config(DEFAULT_CONFIG_PATH)
    assert cfg.gemini.model == "gemini-4-neon"
    assert cfg.gemini.use_temperature is False
    assert cfg.gemini.store_isolated_audit is False
    assert normalize_subject("통합과학") == "SCI"
    assert normalize_module("core") == "ARC_CORE"
    assert cfg.output_dir("SCI").name == "SCI"


def test_core_coverage_requires_zero_missing_extracted_facts():
    bp = _sample_blueprint()
    core_missing = ArcCoreBundle(
        batch_id="B1",
        subject="SCI",
        unit="산과 염기의 중화 반응",
        course="통합과학2",
        central_question="중화 반응에서 이온 수와 온도는 어떻게 변하는가?",
        chapter_thesis="H+와 OH-의 1:1 반응과 발열 특성으로 중화점을 해석한다.",
        sections=[CoreSection(no="01", heading="중화 반응의 정의", prose="산과 염기가 만나 물과 염을 만든다.")],
        coverage_trace=[
            FactCoverageItem(fact_id="F1", section_no="01", source_citation="교과서 p.144", evidence_tag="EXTRACTED")
        ],
    )
    assert core_missing.validate_extracted_coverage(bp) == ["F2"]

    core_full = core_missing.model_copy(
        update={
            "coverage_trace": [
                *core_missing.coverage_trace,
                FactCoverageItem(fact_id="F2", section_no="01", source_citation="학교 학습지 #2", evidence_tag="EXTRACTED"),
            ]
        }
    )
    assert core_full.validate_extracted_coverage(bp) == []


def test_core_rejects_student_metadata_leak():
    with pytest.raises(ValidationError, match="leak"):
        ArcCoreBundle(
            batch_id="B1",
            subject="SCI",
            unit="중화 반응",
            course="통합과학2",
            central_question="핵심 질문",
            chapter_thesis="핵심 명제",
            sections=[CoreSection(no="01", heading="정의", prose="이 개념은 [EXTRACTED] 사실이며 D4 수준이다.")],
            coverage_trace=[FactCoverageItem(fact_id="F1", section_no="01", source_citation="p.1", evidence_tag="EXTRACTED")],
        )


def test_arc_n_item_rejects_missing_trap_type_same_second_best_and_mixed_tags():
    # Valid item passes
    item = ArcNItem.model_validate(_sample_item())
    assert item.answer == 1

    # second_best == answer fails
    with pytest.raises(ValidationError, match="second_best"):
        ArcNItem.model_validate(_sample_item(second_best=1))

    # Missing trap_type on distractor fails
    bad_analyses = [d.model_copy() for d in item.distractor_analyses]
    bad_analyses[1] = bad_analyses[1].model_copy(update={"trap_type": None})
    with pytest.raises(ValidationError, match="trap_type"):
        ArcNItem.model_validate(_sample_item(distractor_analyses=bad_analyses))

    # Mixed evidence tags flag fails
    with pytest.raises(ValidationError, match="evidence_tags_separated"):
        ArcNItem.model_validate(_sample_item(evidence_tags_separated=False))

    # Student-facing leak fails
    with pytest.raises(ValidationError, match="leak"):
        ArcNItem.model_validate(_sample_item(stem="매력적인 오답을 고르시오."))


def test_arc_n_bundle_rejects_unknown_set_id():
    with pytest.raises(ValidationError, match="unknown set_id"):
        ArcNBundle(
            batch_id="B1",
            subject="SCI",
            unit="중화 반응",
            course="통합과학2",
            scope="교과서 p.144",
            sets=[],
            items=[ArcNItem.model_validate(_sample_item(set_id="MISSING_SET"))],
        )


def test_adversarial_audit_invariants():
    with pytest.raises(ValidationError, match="verdict cannot be PASS"):
        AdversarialAuditItem(
            item_id="SCI-N-01",
            verdict="PASS",
            math_formula_ok=False,
            unique_answer_ok=True,
            ambiguity_ok=True,
            curriculum_2022_g1_ok=True,
            source_grounding_ok=True,
            tag_separation_ok=True,
        )
