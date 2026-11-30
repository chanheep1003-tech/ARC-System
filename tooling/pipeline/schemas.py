"""Pydantic v2 schemas and structural invariants for the 4-stage ARC pipeline."""
from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator


LEAK_PATTERNS = [
    re.compile(r"\[(?:EXTRACTED|INFERRED)\]"),
    re.compile(r"(?<![A-Za-z0-9_])(?:EXTRACTED|INFERRED|CONCEPT_ID|CONTENT_LOCK|BATCH_ID|SOURCE_ID|QA_STATUS)(?![A-Za-z0-9_])"),
    re.compile(r"(?<![A-Za-z0-9])D[1-5](?![A-Za-z0-9])"),
    re.compile(r"(?<![A-Za-z])(?:판단축|정답 후보|추론 단계|검토 절차|매력적인 오답|오답 선지|2순위|second-best|true kernel|distractor|reasoning axis|evidence span|진리값|오답 유인|표면 힌트|소거법)(?![A-Za-z0-9])"),
]

TrapType = Literal[
    "CAUSAL_REVERSAL",
    "SCOPE_EXAGGERATION",
    "CONDITION_OMISSION",
    "CONCEPT_CONFUSION",
    "BOUNDARY_VIOLATION",
    "QUANTITATIVE_ERROR",
]
DifficultyLevel = Literal["D1", "D2", "D3", "D4", "D5"]
EvidenceTag = Literal["EXTRACTED", "INFERRED"]


def find_student_leaks(texts: list[str]) -> list[str]:
    hits: list[str] = []
    for txt in texts:
        if not txt:
            continue
        for pat in LEAK_PATTERNS:
            for m in pat.finditer(txt):
                hits.append(m.group(0))
    return sorted(set(hits))


# ---------------- Stage 1: graphify Blueprint ----------------


class SourceDocRef(BaseModel):
    doc_id: str
    filename: str
    rel_path: str
    sha256: str
    doc_type: Literal["textbook", "worksheet", "teacher_note", "past_exam", "reference"]
    page_count: int = Field(default=0, ge=0)
    char_count: int = Field(default=0, ge=0)
    file_uri: str | None = None


class ExtractedFact(BaseModel):
    fact_id: str = Field(min_length=1)
    statement: str = Field(min_length=1)
    condition_result: str = Field(min_length=1)
    exception_note: str | None = None
    source_citation: str = Field(min_length=1)
    tag: Literal["EXTRACTED"] = "EXTRACTED"


class GodNode(BaseModel):
    node_id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    degree: int = Field(ge=1)
    community_id: str = Field(min_length=1)
    linked_fact_ids: list[str] = Field(min_length=1)


class Community(BaseModel):
    community_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    boundary_scope: str = Field(min_length=1)
    node_ids: list[str] = Field(min_length=1)


class InferredBridge(BaseModel):
    bridge_id: str = Field(min_length=1)
    from_node_id: str = Field(min_length=1)
    to_node_id: str = Field(min_length=1)
    path_nodes: list[str] = Field(min_length=2)
    trap_or_link_logic: str = Field(min_length=1)
    supporting_fact_ids: list[str] = Field(min_length=1)
    tag: Literal["INFERRED"] = "INFERRED"


class UnitBlueprint(BaseModel):
    subject: str
    unit: str
    exam_context: str = "DONGBUK_2026_2_FINAL"
    source_manifest: list[SourceDocRef] = Field(default_factory=list)
    extracted_facts: list[ExtractedFact] = Field(min_length=1)
    god_nodes: list[GodNode] = Field(min_length=1)
    communities: list[Community] = Field(min_length=1)
    inferred_bridges: list[InferredBridge] = Field(default_factory=list)

    @model_validator(mode="after")
    def _unique_fact_ids(self) -> UnitBlueprint:
        ids = [f.fact_id for f in self.extracted_facts]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate fact_id in extracted_facts")
        return self


# ---------------- Stage 2: ARC CORE ----------------


class CoreCallout(BaseModel):
    label: str = Field(min_length=1)
    text: str = Field(min_length=1)


class CoreTable(BaseModel):
    headers: list[str] = Field(min_length=2)
    rows: list[list[str]] = Field(min_length=1)
    weights: list[float] | None = None


class CoreContrast(BaseModel):
    left_title: str = Field(min_length=1)
    left_body: str = Field(min_length=1)
    right_title: str = Field(min_length=1)
    right_body: str = Field(min_length=1)


class CoreDiscrimination(BaseModel):
    title: str = Field(min_length=1)
    body: str = Field(min_length=1)


class CoreOptionCheck(BaseModel):
    statement: str = Field(min_length=1)
    why: str = Field(min_length=1)


class CoreSection(BaseModel):
    no: str = Field(min_length=1)
    heading: str = Field(min_length=1)
    prose: str = Field(min_length=1)
    callouts: list[CoreCallout] = Field(default_factory=list)
    tables: list[CoreTable] = Field(default_factory=list)
    contrasts: list[CoreContrast] = Field(default_factory=list)
    discriminations: list[CoreDiscrimination] = Field(default_factory=list)
    option_checks: list[CoreOptionCheck] = Field(default_factory=list)


class FactCoverageItem(BaseModel):
    fact_id: str = Field(min_length=1)
    section_no: str = Field(min_length=1)
    source_citation: str = Field(min_length=1)
    evidence_tag: EvidenceTag


class ArcCoreBundle(BaseModel):
    batch_id: str = Field(min_length=1)
    subject: str
    unit: str
    course: str
    school_line: str = "동북고등학교 1학년"
    central_question: str = Field(min_length=1)
    chapter_thesis: str = Field(min_length=1)
    sections: list[CoreSection] = Field(min_length=1)
    coverage_trace: list[FactCoverageItem] = Field(min_length=1)

    @model_validator(mode="after")
    def _no_student_metadata_leak(self) -> ArcCoreBundle:
        texts: list[str] = [self.central_question, self.chapter_thesis]
        for sec in self.sections:
            texts.extend([sec.heading, sec.prose])
            for c in sec.callouts:
                texts.extend([c.label, c.text])
            for tbl in sec.tables:
                texts.extend(tbl.headers)
                for row in tbl.rows:
                    texts.extend(row)
            for ct in sec.contrasts:
                texts.extend([ct.left_title, ct.left_body, ct.right_title, ct.right_body])
            for d in sec.discriminations:
                texts.extend([d.title, d.body])
            for chk in sec.option_checks:
                texts.extend([chk.statement, chk.why])
        leaks = find_student_leaks(texts)
        if leaks:
            raise ValueError(f"Student metadata leak in ARC_CORE content: {leaks}")
        sec_nos = {s.no for s in self.sections}
        bad_secs = [t.section_no for t in self.coverage_trace if t.section_no not in sec_nos]
        if bad_secs:
            raise ValueError(f"coverage_trace references unknown section_no: {bad_secs}")
        return self

    def validate_extracted_coverage(self, blueprint: UnitBlueprint) -> list[str]:
        covered = {
            t.fact_id
            for t in self.coverage_trace
            if t.evidence_tag == "EXTRACTED"
        }
        return [f.fact_id for f in blueprint.extracted_facts if f.fact_id not in covered]


# ---------------- Stage 2: ARC N° & ARC FINAL ----------------


class SourceCitation(BaseModel):
    source_file: str = Field(min_length=1)
    location: str = Field(min_length=1)
    quote_or_fact: str = Field(min_length=1)
    evidence_tag: EvidenceTag


class DistractorAnalysis(BaseModel):
    option_index: int = Field(ge=1, le=5)
    is_correct: bool
    trap_type: TrapType | None = None
    competitiveness: Literal["CORRECT", "STRONG", "MEDIUM", "WEAK"]
    claim: str = Field(min_length=1)
    axis: str = Field(min_length=1)
    statement_truth: bool
    why: str = Field(min_length=1)
    evidence_ref: str = Field(min_length=1)
    evidence_tag: EvidenceTag

    @model_validator(mode="after")
    def _validate_correct_vs_distractor(self) -> DistractorAnalysis:
        if self.is_correct:
            if self.competitiveness != "CORRECT":
                raise ValueError("Correct option analysis must have competitiveness='CORRECT'")
        else:
            if self.competitiveness == "CORRECT":
                raise ValueError("Distractor analysis cannot have competitiveness='CORRECT'")
            if self.trap_type is None:
                raise ValueError(f"Option {self.option_index} is a distractor and requires trap_type")
        return self


class TableSpec(BaseModel):
    header: list[str] = Field(min_length=2)
    rows: list[list[str]] = Field(min_length=1)
    weights: list[float] | None = None


class MaterialWorkSpec(BaseModel):
    label: str | None = None
    origin: Literal["GENERATED", "SCHOOL_SOURCE", "PUBLIC_DATA"] = "SCHOOL_SOURCE"
    title: str | None = None
    source_ref: str | None = None
    paragraphs: list[str] = Field(default_factory=list)
    table: TableSpec | None = None

    @model_validator(mode="after")
    def _non_empty_material(self) -> MaterialWorkSpec:
        if not self.paragraphs and not self.table:
            raise ValueError("MaterialWorkSpec requires paragraphs or table")
        if self.origin != "GENERATED" and not (self.source_ref or "").strip():
            raise ValueError("MaterialWorkSpec with SCHOOL_SOURCE/PUBLIC_DATA requires source_ref")
        return self


class MaterialSetSpec(BaseModel):
    id: str = Field(min_length=1)
    prompt: str = "다음 글을 읽고 물음에 답하시오."
    works: list[MaterialWorkSpec] = Field(min_length=1)


class ArcNItem(BaseModel):
    item_id: str = Field(min_length=1)
    set_id: str | None = None
    stem: str = Field(min_length=1)
    passage: list[str] = Field(default_factory=list)
    view: list[str] | None = None
    table: TableSpec | None = None
    options: list[str] = Field(min_length=5, max_length=5)
    answer: int = Field(ge=1, le=5)
    second_best: int = Field(ge=1, le=5)
    difficulty: DifficultyLevel
    family: str = Field(min_length=1)
    balance: Literal["CORE_EXAM_POINT", "ADVANCED_DISCRIMINATION"]
    reasoning_steps: int = Field(ge=1)
    immediate_elimination: int = Field(ge=0, le=4)
    scope_refs: list[str] = Field(min_length=1)
    source_citations: list[SourceCitation] = Field(min_length=1)
    answer_logic: str = Field(min_length=1)
    distractor_analyses: list[DistractorAnalysis] = Field(min_length=5, max_length=5)
    evidence_tags_separated: bool = True
    source_origin: Literal["PAST_EXAM_VARIATION", "AI_ORIGINAL"] = "PAST_EXAM_VARIATION"
    past_exam_ref: str | None = None

    @field_validator("options")
    @classmethod
    def _non_empty_options(cls, opts: list[str]) -> list[str]:
        if any(not o.strip() for o in opts):
            raise ValueError("All 5 options must be non-empty")
        return opts

    @model_validator(mode="after")
    def _validate_item_invariants(self) -> ArcNItem:
        if self.second_best == self.answer:
            raise ValueError(f"{self.item_id}: second_best cannot equal answer ({self.answer})")
        if not self.evidence_tags_separated:
            raise ValueError(f"{self.item_id}: evidence_tags_separated must be True")

        indices = [d.option_index for d in self.distractor_analyses]
        if sorted(indices) != [1, 2, 3, 4, 5]:
            raise ValueError(f"{self.item_id}: distractor_analyses must cover option_index 1..5 exactly once")

        correct_rows = [d for d in self.distractor_analyses if d.is_correct]
        if len(correct_rows) != 1 or correct_rows[0].option_index != self.answer:
            raise ValueError(f"{self.item_id}: distractor_analyses is_correct must match answer={self.answer}")

        claims = [d.claim.strip() for d in self.distractor_analyses]
        if len(set(claims)) != 5:
            raise ValueError(f"{self.item_id}: duplicate claim keys in distractor_analyses")

        student_texts = [self.stem, *self.passage, *(self.view or []), *self.options]
        if self.table:
            student_texts.extend(self.table.header)
            for row in self.table.rows:
                student_texts.extend(row)
        leaks = find_student_leaks(student_texts)
        if leaks:
            raise ValueError(f"{self.item_id}: student-facing text leak detected: {leaks}")
        return self


class ArcNBundle(BaseModel):
    batch_id: str = Field(min_length=1)
    subject: str
    unit: str
    course: str
    school_line: str = "동북고등학교 1학년"
    scope: str = Field(min_length=1)
    exam_context: str | None = "DONGBUK_2026_2_FINAL"
    sets: list[MaterialSetSpec] = Field(default_factory=list)
    items: list[ArcNItem] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_set_refs(self) -> ArcNBundle:
        ids = [it.item_id for it in self.items]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate item_id in ArcNBundle")
        set_ids = {s.id for s in self.sets}
        for it in self.items:
            if it.set_id is not None and it.set_id not in set_ids:
                raise ValueError(f"{it.item_id} references unknown set_id {it.set_id!r}")
        return self


class SchoolExamProfile(BaseModel):
    school: str = "동북고등학교"
    subject: str
    analyzed_exams: list[str] = Field(min_length=1)
    stem_form_ratios: dict[str, float] = Field(min_length=1)
    option_length_stats: dict[str, float] = Field(min_length=1)
    stimulus_type_ratios: dict[str, float] = Field(min_length=1)
    difficulty_curve: dict[DifficultyLevel, int] = Field(min_length=1)
    point_distribution: dict[str, Any] = Field(min_length=1)


class ArcFinalItem(ArcNItem):
    points: float = Field(gt=0)
    time_class: Literal["SHORT", "STANDARD", "LONG"]


class ArcFinalBundle(BaseModel):
    batch_id: str = Field(min_length=1)
    subject: str
    unit: str
    course: str
    school_line: str = "동북고등학교 1학년"
    scope: str = Field(min_length=1)
    exam_context: str | None = "DONGBUK_2026_2_FINAL"
    profile: SchoolExamProfile
    sets: list[MaterialSetSpec] = Field(default_factory=list)
    items: list[ArcFinalItem] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_set_refs(self) -> ArcFinalBundle:
        ids = [it.item_id for it in self.items]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate item_id in ArcFinalBundle")
        set_ids = {s.id for s in self.sets}
        for it in self.items:
            if it.set_id is not None and it.set_id not in set_ids:
                raise ValueError(f"{it.item_id} references unknown set_id {it.set_id!r}")
        return self


# ---------------- Stage 3: Isolated Audit Reports ----------------


class BlindSolveItem(BaseModel):
    item_id: str = Field(min_length=1)
    derived_answer: int = Field(ge=1, le=5)
    first_pass_top3: list[int] = Field(min_length=1, max_length=3)
    second_best: int = Field(ge=1, le=5)
    perceived_difficulty: DifficultyLevel
    flags: list[Literal["a", "b", "c", "d", "e"]] = Field(default_factory=list)
    reasoning_summary: str = Field(min_length=1)


class BlindSolveBatch(BaseModel):
    items: list[BlindSolveItem] = Field(min_length=1)


class AuditDefect(BaseModel):
    code: str = Field(min_length=1)
    severity: Literal["FAIL", "WARN"]
    detail: str = Field(min_length=1)
    fix_instruction: str = Field(min_length=1)


class AdversarialAuditItem(BaseModel):
    item_id: str = Field(min_length=1)
    verdict: Literal["PASS", "FAIL"]
    math_formula_ok: bool
    unique_answer_ok: bool
    ambiguity_ok: bool
    curriculum_2022_g1_ok: bool
    source_grounding_ok: bool
    tag_separation_ok: bool
    counterexample: str | None = None
    defects: list[AuditDefect] = Field(default_factory=list)

    @model_validator(mode="after")
    def _fail_requires_defect_or_flag(self) -> AdversarialAuditItem:
        all_ok = (
            self.math_formula_ok
            and self.unique_answer_ok
            and self.ambiguity_ok
            and self.curriculum_2022_g1_ok
            and self.source_grounding_ok
            and self.tag_separation_ok
        )
        if not all_ok and self.verdict == "PASS":
            raise ValueError(f"{self.item_id}: verdict cannot be PASS when an audit boolean is False")
        if self.verdict == "FAIL" and not self.defects:
            raise ValueError(f"{self.item_id}: FAIL verdict requires at least one defect")
        return self


class AdversarialAuditBatch(BaseModel):
    items: list[AdversarialAuditItem] = Field(min_length=1)


class CoreAuditReport(BaseModel):
    verdict: Literal["PASS", "FAIL"]
    source_grounding_ok: bool
    tag_separation_ok: bool
    curriculum_2022_g1_ok: bool
    defects: list[AuditDefect] = Field(default_factory=list)


class BatchAuditSummary(BaseModel):
    module: Literal["ARC_CORE", "ARC_N", "ARC_FINAL"]
    loop_index: int = Field(ge=0)
    passed_ids: list[str] = Field(default_factory=list)
    failed_ids: list[str] = Field(default_factory=list)
    rejected_ids: list[str] = Field(default_factory=list)
    blind_mismatch_count: int = Field(default=0, ge=0)
    status: Literal["PASS", "REPAIR_NEEDED", "PARTIAL_REJECTED"]
