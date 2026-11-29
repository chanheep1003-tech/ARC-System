# ARC CORE Pure B&W Rail Editorial Layout V2.0
DATE: 2026-11-29
STATUS: ACTIVE-DEV (사용자 승인 시안 `ARC_CORE_개념페이지_v6`, 2026-11-29)
BASE: templates/ARC_PDF_LAYOUT_MASTER_V2.4.md
SUPERSEDES: templates/core/ARC_CORE_BW_OPEN_EDITORIAL_V1.0.md
REFERENCE_SAMPLE: templates/core/samples/ARC_CORE_CONCEPT_PAGE_V6_REFERENCE.html
OVERRIDES: V2.4 §8 ARC CORE, §8-A 허용 요소, TYPOGRAPHY TOKENS — ARC_CORE, 색상 의미(MUST/CONFUSING)
ALSO OVERRIDES: ARC_CORE_BW_OPEN_EDITORIAL_V1.0.md 전체(표지 모듈 1은 그대로 계승)
UNCHANGED: 제품 격리(HARD LOCK), 시맨틱 페이지네이션, 폰트 weight 하한, 파일명 규칙, N°·FINAL 규칙 전부

---

## 0. 2026-11-28~29 사용자 결정 반영
- 전 제품 순수 흑백(Pure B&W). 컬러 띠·포인트색·회색 면 채움 없음(잉크 절약).
- 로고는 승인 락업 원본만 사용, 재생성 금지.
- CORE 본문은 "본문 1단 + 우측 주석 레일" 구조로 확정.
- 개념 CHECK(O/X 확인 블록) 폐지 → 개념 끝 **심화** 블록으로 대체.

## 1. 페이지 프레임 (A4 210×297mm)
| 항목 | 값 |
|---|---|
| 좌우 여백 | 52pt(≈18.3mm) |
| 러닝헤드 | 상단 30pt 위치. 좌 `ARC CORE`(800, 자간 .08em) — 0.6pt 괘선 — 우 `PART n · 파트명` |
| 본문 영역 | 상단 54pt ~ 하단 56pt |
| 러닝풋 | 0.6pt 괘선 위. 좌 `ARC CORE · 과목`, 중앙 쪽번호(11.5px 800), 우 단원명. 보조 정보는 #55585E |
| 본문 칼럼 | 가변(전체 − 레일 140pt − 간격 36pt) |
| 주석 레일 | 폭 140pt, 본문과 0.5pt 세로 괘선으로 구분 |

## 2. 주석 레일(rail) — §8-A HARD LOCK의 예외 정의
레일은 **독립 reading lane이 아니라 본문에 딸린 방주(傍註)**다. 다음을 모두 지키면 `CORE_TWO_COLUMN_FLOW`로 판정하지 않는다.
- 개념(section) 단위로 본문과 같은 grid 행에 묶는다(`section.sec` = main + aside.rail). 레일 내용이 다음 개념으로 흘러넘치면 FAIL.
- 레일 첫 노트는 원문 인용(`.src`) 높이에서 시작(개념 머리 아래 약 62pt).
- 레일에 들어갈 수 있는 노트: `용어`, `암기 TIP`, `더 알기`, `기출 포인트` 4종만. 본문 설명·표·문항은 금지.
- 레일 노트 높이 합 ≤ 해당 개념 본문 높이. 넘치면 노트를 줄인다(본문을 늘려 맞추지 않음).
- 레일이 비어도 장식으로 채우지 않는다.

## 3. 타이포그래피 토큰 (px는 96dpi 렌더 기준)
| 토큰 | 크기 | weight | 행간 | 비고 |
|---|---|---|---|---|
| 본문 `p`, 핵심 정리 | 13px(9.75pt) | 400 / 강조 800 | 1.62 | V2.4 하한 9.6pt 준수 |
| 원문 인용 `.src` | 12.2px | Serif 400 | 1.66 | 출처 9px 700 #55585E |
| 대조·MUST·심화 본문 | 12.4px(9.3pt) | 400 | 1.58~1.66 | SUPPORT 범위 |
| 표 본문 | 12px(9pt) | 400 | 1.4 | 표 머리 10.5px 700 |
| 레일 | 11.4px(8.55pt) | 400, 표제어 700 | 1.55 | 출처 10px #55585E |
| 개념 번호 | 32px | 800 | .9 | 자간 −.04em |
| 개념명 | 19px | 800 | 1.2 | 자간 −.025em |
| 기능 라벨(핵심 정리·MUST 등) | 9~10px | 800 | — | 자간 .12~.16em |
- 본문 색 #1B1D21, 보조 #55585E. 70% 이하 회색 본문 금지(V2.4 유지).
- `word-break: keep-all` 필수(한글 단어 중간 줄바꿈 금지). 양끝맞춤 금지.
- 강조는 굵게 + 1.2pt 밑줄 하나만. 형광·색 강조 없음.

## 4. 모듈 사양 (닫힌 4면 박스 금지 — 모든 모듈은 위/아래 괘선 또는 왼쪽 바)
| 모듈 | class | 조판 |
|---|---|---|
| 개념 머리 | `.ch` | 번호·개념명·(기출 배지)·우측 조항. 하단 1.8pt 괘선 |
| 기출 배지 | `.ch small` | 0.8pt 외곽선, 9.5px. ★1~2개만. **근거 기출이 있을 때만** 표시 |
| 원문 인용 | `.src` | 왼쪽 2pt 바, Serif, 끝에 출처(제n항) |
| 기능 라벨 | `.k` | 라벨 + 오른쪽으로 0.5pt 회색(#B9B9B9) 헤어라인 |
| 핵심 정리 목록 | `ol.pts` | ①②③ 행잉 인덴트 20px. 3개 이하 |
| 바른/틀린 대조 | `.cx` | 위 1.2pt·아래 0.8pt 괘선 + 가운데 0.5pt 세로선. 틀린 표기는 #55585E + 취소선 |
| MUST | `.mc > div` | 왼쪽 3pt 실선 바 |
| CONFUSING | `.mc > div.c` | 왼쪽 3pt **점선** 바 (V2.4 버건디 대체) |
| 표 | `table` | Booktabs: 위 1.1pt, 머리 아래 0.6pt, 행 0.4pt #B9B9B9, 마지막 0.9pt. 세로선 없음, 왼쪽 정렬 |
| 심화 | `.deep` | 위 2.4pt + 아래 0.9pt 괘선. 머리에 검정 반전 라벨 `심화`(9.5px) + 13.2px 800 제목. 내부 ①② 행잉 인덴트 또는 표 |
| 레일 노트 | `.sn` | 라벨 9px 800 + 0.8pt 괘선. 표제어 700 한 줄 → 설명 |
| 암기 TIP | `.sn.tip` | 위 1.6pt·아래 0.8pt 괘선(박스 아님) |
- 검정 면 채움은 `심화` 라벨 하나만 허용(잉크 최소).
- 폐지: `.chk`(개념 CHECK), 4면 박스형 MUST/CONFUSING/○×표/TIP, 회색 tint 면.

## 5. 간격 리듬
- 개념 사이 14pt. 개념 머리 → 원문 11pt.
- 라벨 위 12pt / 아래 5pt (heading 위 여백 > 아래 여백 유지).
- 대조·MUST 블록 위 10~11pt, 심화 위 13pt.
- 한 쪽에 개념 1~3개. 마지막 요소 하단과 러닝풋 사이 ≥ 12pt.

## 6. PREFLIGHT 추가 항목
- `CORE_RAIL_OVERFLOW = 0` (레일 노트가 자기 section 밖으로 넘침)
- `CORE_CLOSED_BOX = 0` (4면 테두리 요소)
- `CORE_BODY_SIZE ≥ 12.8px`
- `CORE_FOOT_CLEARANCE ≥ 12pt`
- `CORE_CHECK_BLOCK = 0` (폐지 모듈 잔존)
