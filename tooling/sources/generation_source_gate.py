#!/usr/bin/env python3
"""Validate the 70/30 source mix and auditable original-item provenance.

This checks records, not the truth of the underlying exam or a student's answer.
Source content, scope and independent solving still require their own reviews.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

POLICY_VERSION = "ARC-SOURCE-MIX-V1.0"
PAST_MODES = {"SELECT_ORIGINAL", "PRESERVE_CORE", "VERIFIED_VARIANT"}
PAST_KINDS = {"SCHOOL_EXAM", "NATIONAL_MOCK", "KICE_EXAM", "CSAT"}
# Policy §10 (user directive 2026-12-04): textbook/worksheet foundation, Drive materials for advanced items.
FOUNDATION_VERSION = "ARC-SOURCE-FOUNDATION-V1.0"
DRIVE_KINDS = {"OTHER_SCHOOL_EXAM", "KICE_MOCK", "NATIONAL_MOCK", "UPPER_SUBJECT_BOOK", "WORKBOOK", "EXTERNAL_TEXT"}
HARD_LEVELS = {"D4", "D5"}


def is_extension_item(it: dict[str, Any]) -> bool:
    level = str(it.get("actual_difficulty", it.get("difficulty", ""))).upper()
    layer = str(it.get("arc_n_layer", "")).upper()
    return level in HARD_LEVELS or layer == "ADVANCED_DISCRIMINATION" or bool(it.get("application_item"))


def targets(count: int) -> tuple[int, int]:
    if type(count) is not int or count < 1:
        raise ValueError("item_count must be a positive integer")
    past = (count * 7 + 5) // 10  # nearest integer; half goes to past exams
    return past, count - past


def item_rows(bundle: dict[str, Any]) -> list[Any]:
    # Production's sets describe shared works; questions live in flat items.
    if isinstance(bundle.get("items"), list):
        return bundle["items"]
    if isinstance(bundle.get("sets"), list):
        return [it for group in bundle["sets"] if isinstance(group, dict)
                for it in (group.get("items") if isinstance(group.get("items"), list) else [])]
    return []


def analyze(bundle: dict[str, Any]) -> dict[str, Any]:
    rows = item_rows(bundle)
    findings = []
    def fail(code: str, message: str, iid: str | None = None):
        row = {"severity": "FAIL", "code": code, "message": message}
        if iid is not None:
            row["item_id"] = iid
        findings.append(row)

    meta = bundle.get("source_composition")
    if not isinstance(meta, dict) or meta.get("policy_version") != POLICY_VERSION:
        fail("SOURCE_POLICY_MISSING", f"source_composition.policy_version must be {POLICY_VERSION}")
    count = len(rows)
    if not count:
        fail("SOURCE_ITEMS_EMPTY", "Source mix requires at least one item")
    declared = bundle.get("item_count", count)
    if type(declared) is not int or declared != count:
        fail("SOURCE_ITEM_COUNT_MISMATCH", "Declared count must include every MCQ and constructed-response item")
    seen = set()
    families = set()
    past = creative = 0
    for it in rows:
        if not isinstance(it, dict):
            fail("SOURCE_ITEM_INVALID", "Every item must be a mapping")
            continue
        iid = str(it.get("item_id", "")).strip()
        if not iid or iid in seen:
            fail("SOURCE_ITEM_ID_INVALID", "Item IDs must be nonempty and unique", iid)
        seen.add(iid)
        p = it.get("provenance")
        if not isinstance(p, dict):
            fail("SOURCE_PROVENANCE_MISSING", "Every item requires provenance", iid)
            continue
        mode = p.get("mode")
        if mode in PAST_MODES:
            past += 1
            if p.get("source_kind") not in PAST_KINDS:
                fail("NOT_ACTUAL_PAST_EXAM", "Publisher exercises, official samples and prior AI items are not actual past exams", iid)
            for field in ("source_id", "source_item_number", "source_locator", "source_answer_ref", "origin_family_id", "core_preserved"):
                if not isinstance(p.get(field), str) or not p[field].strip():
                    fail("SOURCE_REFERENCE_MISSING", f"provenance.{field} is required", iid)
            if p.get("source_review_status") != "CONTENT_VERIFIED":
                fail("SOURCE_UNVERIFIED", "Keyword matches and header-only checks cannot certify an original item", iid)
            if mode != "SELECT_ORIGINAL" and not p.get("modification_log"):
                fail("SOURCE_CHANGE_LOG_MISSING", "Edited/variant items require a modification log", iid)
            fam = str(p.get("origin_family_id", "")).strip()
            if fam and fam in families:
                fail("ORIGINAL_FAMILY_REPEATED", "Numeric or wording variants of the same original cannot inflate set diversity", iid)
            families.add(fam)
        elif mode == "AI_ORIGINAL":
            creative += 1
            refs = p.get("school_scope_refs")
            if not isinstance(refs, list) or not refs or not all(isinstance(ref, str) and ref.strip() for ref in refs):
                fail("CREATIVE_SCOPE_EVIDENCE_MISSING", "Creative items require current school/textbook scope references", iid)
            if not isinstance(p.get("design_purpose"), str) or not p["design_purpose"].strip():
                fail("CREATIVE_PURPOSE_MISSING", "Creative item must record what current-scope task it evaluates", iid)
        else:
            fail("SOURCE_MODE_INVALID", "Use an original/edited/variant past exam or AI_ORIGINAL", iid)
    # §10 foundation: every item stands on the textbook / supplementary worksheet; advanced items extend with Drive material.
    foundation = isinstance(meta, dict) and meta.get("foundation_version") == FOUNDATION_VERSION
    warnings = []
    if not foundation:
        warnings.append({"severity": "WARN", "code": "SOURCE_FOUNDATION_UNDECLARED",
                         "message": f"source_composition.foundation_version {FOUNDATION_VERSION} not declared; §10 not checked"})
    else:
        drive_ids = set()
        ext_total = 0
        for it in rows:
            if not isinstance(it, dict) or not isinstance(it.get("provenance"), dict):
                continue
            iid = str(it.get("item_id", "")).strip()
            p = it["provenance"]
            base = p.get("scope_base_refs") or p.get("school_scope_refs")
            if not isinstance(base, list) or not base or not all(isinstance(r, str) and r.strip() for r in base):
                fail("SCOPE_BASE_MISSING", "Every item needs scope_base_refs to the textbook or supplementary worksheet", iid)
            if not is_extension_item(it):
                continue
            ext_total += 1
            refs = p.get("drive_refs")
            ok = [r for r in refs if isinstance(r, dict) and str(r.get("drive_id") or r.get("title") or "").strip()
                  and str(r.get("kind", "")).upper() in DRIVE_KINDS] if isinstance(refs, list) else []
            if not ok:
                fail("DRIVE_EXTENSION_MISSING", "Advanced/D4+/application items must name the Drive material they use", iid)
                continue
            if any(str(r.get("scope_check", "")).upper() != "IN_SCOPE" for r in ok):
                fail("DRIVE_SCOPE_UNCHECKED", "Drive material must be solvable with current-scope knowledge (scope_check: IN_SCOPE)", iid)
            drive_ids |= {str(r.get("drive_id") or r.get("title")).strip() for r in ok}
        if ext_total >= 4 and len(drive_ids) < 2:
            fail("DRIVE_SOURCE_NARROW", f"{ext_total} advanced items draw on {len(drive_ids)} Drive source(s); use at least 2")
    expected = targets(count) if count else (0, 0)
    if (past, creative) != expected:
        fail("SOURCE_MIX_MISMATCH", f"Expected past/creative {expected[0]}/{expected[1]}, got {past}/{creative}")
    return {"tool": POLICY_VERSION, "status": "FAIL" if findings else "PASS",
            "item_count": count, "past_exam_count": past, "ai_original_count": creative,
            "target_past_exam_count": expected[0], "target_ai_original_count": expected[1],
            "foundation_checked": foundation, "findings": findings, "warnings": warnings,
            "semantic_source_truth_verified_by_runner": False}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = yaml.safe_load(args.bundle.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("bundle must be a mapping")
    result = analyze(data)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
