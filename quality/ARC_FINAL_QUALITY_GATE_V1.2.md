# ARC_FINAL_QUALITY_GATE_V1.2
VERSION: 1.2
DATE: 2026-11-29
BASE: ARC_FINAL_QUALITY_GATE_V1.1 (§0~§10 유지, §11~§18 추가)
EXEC: tooling/final/final_quality_gate.py
STATUS: ACTIVE
VALIDATION_MARKER: DONGBUK_MULTI_EXAM_FINAL_CALIBRATION_20260926
ROLE: ARC FINAL 전용 난이도·문항질·세트실전성 승인 게이트
ACTUAL_EXAM_CORPUS_SIZE: 16
SCHOOL_DEFAULT: 동북고등학교

## 0. PURPOSE
ARC FINAL은 단순히 ARC_N에서 어려운 문제를 모은 제품이 아니다.
실제 시험 직전 1회분 실전 세트로서 범위 충실도, 난도 곡선, 변별력, 오답 경쟁력, 시간 압박 현실성을 동시에 만족해야 한다.

FINAL은 아래 두 프로필이 모두 PASS여야 CONTENT_LOCK 가능:
- DIFFICULTY_PROFILE
- ITEM_QUALITY_PROFILE

## 1. HARD FAIL
다음 중 하나면 FINAL_RELEASE 금지:
- 정답이 유일 최장/최상세 선지인 패턴이 반복되어 길이로 답 추측 가능
- 5지선다인데 즉시 제거 가능한 선지 3개 이상인 문항이 세트에 반복
- D3+ 문항인데 strong distractor 2개 미만
- D4/D5 표방 문항이 실제로 1단계 직접확인
- 범위 밖 지식, 지엽 암기, 말장난, 조건 부족으로 어렵게 만듦
- 동일 판단축/풀이경로가 세트에서 반복되어 체감 난도만 부풀림
- 정답 단서가 stem/보기/선지 길이·문체에서 과도하게 노출
- 자료가 장식이고 정답 결정에 쓰이지 않음
- SCHOOL_RELATIVE=BELOW_SCHOOL 문항이 이유 없이 포함
- 학교자료/교과서 근거 추적 불가
- ANSWER_KEY 불완전, 복수정답, 근거 오류
- 시간 소모가 추론이 아니라 불필요한 독해/계산노동에서 발생

## 2. DIFFICULTY PROFILE — SUBJECT SCHOOL ANCHOR

ARC FINAL에는 전 과목 공통 고정 난도곡선을 강제하지 않는다.

기본 원칙:
FINAL = 실제 동북고 해당 과목 시험 난도대의 모의고사

실제 기출 코퍼스:
quality/anchors/DONGBUK_ACTUAL_EXAM_DIFFICULTY_CORPUS_V1.0.yaml

과목별 ACTIVE anchor:
- KOR → KOR_DONGBUK_MULTI_EXAM_DIFFICULTY_ANCHOR_V1.0
- SOC → SOC_DONGBUK_MULTI_EXAM_DIFFICULTY_ANCHOR_V1.0
- SCI-REDOX → SCI_REDOX_DONGBUK_MULTI_EXAM_DIFFICULTY_ANCHOR_V1.0
- HIS → 현재 FINAL 비활성

FINAL은 다음 네 값이 subject anchor tolerance 내에 있어야 한다.
- D1+D2 share
- D3 share
- D4+D5 share
- mean difficulty level

추가:
- 후반부 변별 문항 수가 anchor 최소값 이상
- LONG 문항이 3개 이상 연속하지 않음
- 고난도가 단순 장문노동/계산노동/범위 밖 지식에서 발생하지 않음

SCHOOL_MULTI_EXAM_ANCHOR 모드에서 anchor가 없으면
FINAL_SCHOOL_ANCHOR_MISSING = HARD FAIL.

### 2A. KOR TARGET
center:
- D1+D2 ≈ 0.343
- D3 ≈ 0.400
- D4+D5 ≈ 0.257
- mean ≈ 2.89

허용 tolerance는 anchor 파일을 따른다.
이는 2025-2 중간/기말 + 2026-1 중간/기말 실제 4회 시험을 앙상블한 값이다.

### 2B. SOC TARGET
center:
- D1+D2 ≈ 0.310
- D3 ≈ 0.472
- D4+D5 ≈ 0.218
- mean ≈ 2.87

사회는 '있는 대로 고르기', 사상가/원칙 비교, 지도·통계·그래프 적용이 SCHOOL_STANDARD 층에도 자주 포함된다.
D4 비율만 기계적으로 늘리지 않는다.

### 2C. SCI-REDOX TARGET
center:
- D1+D2 ≈ 0.301
- D3 ≈ 0.391
- D4+D5 ≈ 0.308
- mean ≈ 2.97

가장 높은 관련성:
2025-2 통합과학2 중간고사 산화·환원 실제 8~12번.

직접 범위 문항군의 구조 난도:
- Q8 D3
- Q9 D2
- Q10 D4
- Q11 D3
- Q12 D4

이 5문항은 current scope direct anchor이므로 65% 가중.
동북고 통합과학 4회 전체 난도 코퍼스를 35% 혼합해 소표본 과적합을 줄인다.

### 2D. CALIBRATION BEHAVIOR
학교보다 쉬우면:
- 빈출 학교형 문제에서 distractor와 reasoning depth를 강화
- 기본문항을 모두 제거하지 않음
- 범위 밖 개념으로 올리지 않음

학교보다 어려우면:
- 낯선 형식/과도한 조건/자료량을 줄임
- strong distractor는 유지
- 학교 실제 난도대로 되돌림

FINAL은 더 어려울수록 좋은 제품이 아니다.
실제 시험과 비슷한 난도 곡선이어야 좋은 FINAL이다.

## 3. ITEM QUALITY PROFILE
각 문항 최소 기록:
ITEM_ID
ACTUAL_DIFFICULTY
REASONING_STEPS
STRONG_DISTRACTOR_COUNT
EFFECTIVE_CHOICE_COUNT
FIRST_PASS_PLAUSIBLE_CANDIDATES
SECOND_BEST_OPTION
SECOND_BEST_REFUTATION
IMMEDIATE_ELIMINATION_COUNT
CORRECT_IS_LONGEST
LONGEST_TO_MEDIAN_RATIO
CORRECT_DETAIL_OUTLIER
ANSWER_EVIDENCE
SCOPE_TRACE
EXPECTED_TIME_CLASS

FINAL 문항 합격:
- D3+: strong distractor >=2
- D3+: plausible candidates >=3
- D4/D5: effective choices >=4
- second-best가 실제로 매력적이지만 한 근거로 명확히 탈락
- 길이/문체/절대어가 정답 단서가 아님
- 실제 사고단계가 난도표기와 일치

## 4. ANSWER-LENGTH SET AUDIT
ITEM_COUNT >= 10:
- LONGEST_OPTION_IS_KEY_RATE <= 0.30 권장
- 0.30 초과: REVISE
- 0.40 초과: FAIL

추가:
- 정답 선지 평균 길이가 오답 선지 평균보다 일관되게 길면 재작성
- 특정 정답번호 위치에서 유독 긴 선지가 반복되면 POSITION_LENGTH_BIAS
- 정답만 교과서형 완결설명이고 오답은 짧은 파편이면 FAIL

## 5. DISTRACTOR ADVERSARIAL REVIEW
각 D3+ 문항에서 독립 검수자는 정답을 숨긴 상태로:
1. first-pass 후보 2~3개를 고름
2. 가장 매력적인 오답 SECOND_BEST를 지정
3. 왜 학생이 고를 수 있는지 오개념/부분진실 근거 기록
4. 왜 최종적으로 틀렸는지 정확한 한 축으로 반박
5. 정답을 제거해도 다른 오답끼리 품질이 무너지지 않는지 확인

SECOND_BEST가 지정 불가능하면 문항은 너무 쉬운 것으로 본다.

## 6. DONGBOOK REALISM
FINAL은 다음 학교 대비 특성을 우선한다.
- 학교자료/보충자료의 핵심 판단축
- 실제 기출에서 반복되는 자료 처리 방식과 난도 흐름
- 보기/자료/조건을 읽고 구분하는 부담
- 단순 암기보다 적용·비교·복합판단
- 과목별 MASTER가 정의한 학교형 문항 DNA

'동북고스럽다'는 막연한 문체 모사가 아니라 검증된 자료/기출 구조 근거로만 판정한다.

## 7. TIME-PRESSURE REALISM
문항마다 EXPECTED_TIME_CLASS:
SHORT / STANDARD / LONG

세트 FAIL:
- LONG 문항이 연속 3개 이상
- 난도 대부분이 읽기량에서 발생
- 후반부에 LONG + D5가 과도하게 몰려 실제 시험시간을 비현실적으로 초과
- 계산노동/문장해독 노동이 개념 추론보다 큼

## 8. FINAL RELEASE GATE
FINAL_DIFFICULTY=PASS
FINAL_ITEM_QUALITY=PASS
ANSWER_LENGTH_BIAS=PASS
DISTRACTOR_COMPETITIVENESS=PASS
SCOPE_FIDELITY=PASS
UNIQUE_ANSWER=PASS
ANSWER_KEY_COMPLETE=PASS
PRODUCT_ISOLATION=PASS
PDF_QC=PASS

하나라도 FAIL이면 FINAL_RELEASE=BLOCKED.

## 9. CANARY FAULT INJECTION
FINAL CANARY에 의도적으로 다음 결함을 주입하고 차단 여부를 확인:
- 정답만 30% 이상 긴 문항
- 즉시 제거 오답 3개
- D4 라벨이지만 1단계 풀이
- 동일 판단축 3문항 반복
- 정답 절대어 힌트
- 근거 없는 고난도 선지
- 후반 LONG 문항 과밀

모든 결함이 gate에서 차단되어야 FINAL_CANARY_PASS.




## 10. MULTI-EXAM ANCHOR PROVENANCE
FINAL_DIFFICULTY PASS에는 다음이 내부적으로 확인되어야 한다.

FINAL_ANCHOR_PROVENANCE:
  MODE: SCHOOL_MULTI_EXAM_ANCHOR
  SUBJECT:
  ANCHOR_ID:
  SOURCE_EXAM_COUNT:
  CORPUS:
  CONFIDENCE:

KOR/SOC는 source_exam_count >= 4를 기대한다.
SCI-REDOX는 direct-scope actual item group + broader science ensemble을 사용한다.

실제 학생 정답률이 없는 한 이 난도는 STRUCTURAL_CALIBRATION이다.
이를 실측 정답률 기반 난도로 표현하지 않는다.


---

## 11. V1.2 변경 요약 (2026-11-29 사용자 지시: "FINAL 출제 규칙 업그레이드")
V1.1은 난도 분포와 선지 품질을 잠갔다. V1.2는 "실제 시험지 한 부"로서 빠져 있던 것을 잠근다.
1. 난도 기준 충돌 정리(§12)
2. 시험 구조 일치: 문항 수·배점·파트 배분(§13)
3. 배점 설계(§14)
4. 풀이 시간 예산(§15)
5. 서술형 채점 기준(§16)
6. 판단축 반복·정답 위치(§17)
7. 회차 간 균형(§18)

§0~§10은 그대로 유효하며, 충돌하면 §11 이후가 우선한다.

## 12. DIFFICULTY AUTHORITY — 난도 기준 우선순위
`ARC_DIFFICULTY_ENGINE_V1.5` §22의 "ARC_FINAL — 20 items" 고정 분포(D4+D5 ≥ 30%)와 본 게이트 §2의 학교 앵커(KOR D4+D5 ≈ 0.257)가 충돌한다.

우선순위:
1. 과목별 학교 다회 앵커(§2, `SCHOOL_MULTI_EXAM_ANCHOR`) — 앵커가 있으면 이것만 쓴다.
2. 앵커가 없고 `difficulty_anchor_required`가 false인 초안 검토 — 난이도 엔진 §22 고정 분포를 참고값으로만 쓴다(`FIXED_PROFILE`). 이 상태의 FINAL은 출판할 수 없다.
3. 앵커가 없고 required가 true이면 `FINAL_SCHOOL_ANCHOR_MISSING` = HARD FAIL (V1.1과 같음).

따라서 "D4+D5 30% 이상"은 FINAL 출판 기준이 아니다. 영어(ENG)는 아직 학교 다회 앵커가 등록되지 않았으므로 ENG FINAL 출판은 앵커 등록 전까지 막힌다.

## 13. EXAM BLUEPRINT FIDELITY — 시험 구조 일치
FINAL 1회분은 실제 시험지와 같은 골격이어야 한다. 근거: `ops/exams/DONGBUK_2026_2_FINAL_SCOPE_NOTICE.yaml`(학교 공지), 영어는 `quality/english/ARC_ENG_EXAM_TYPES_V1.0.yaml`의 `arc_final_blueprint`.

| 과목 | 선택형 | 서술형 | 파트 |
|---|---|---|---|
| KOR | 22문항 80점 | 4문항 20점 | — |
| ENG | 34문항 80점 | 4문항 20점 | 유형 배치표 고정 |
| SOC | 22문항 90점 | 2문항 10점 | A 7+서술1, B 7+서술1, C 8 |
| SCI | 24문항 80점 | 4문항 20점 | A·B·C·D (문항 수 공지 없음 → 범위 쪽수 비례로 계획) |

판정:
- 선택형 문항 수 ≠ 공지 → `BLUEPRINT_SELECTED_COUNT_MISMATCH`
- 서술형 문항 수 ≠ 공지 → `BLUEPRINT_ESSAY_COUNT_MISMATCH`
- 파트별 선택형/서술형 수가 공지와 다름 → `BLUEPRINT_PART_MISMATCH`
- 공지에 파트별 문항 수가 없는 과목(SCI)은 파트 판정을 하지 않는다. 대신 계획 카드에 쪽수 비례 배분을 적는다.

## 14. POINTS DESIGN — 배점 설계
- 선택형 배점 합 = 공지 선택형 배점, 서술형 배점 합 = 공지 서술형 배점. 다르면 `POINTS_SUM_MISMATCH`.
- 배점은 0.1점 단위. (`POINTS_STEP_INVALID`)
- 난도와 배점이 거꾸로 가지 않는다: D1~D2 문항의 최고 배점 ≤ D4~D5 문항의 최저 배점. 어기면 `POINTS_DIFFICULTY_INVERSION`.
- 선택형 배점이 모두 같으면 `POINTS_FLAT`(경고). 학교 시험은 보통 2~3단계 배점을 쓴다. 영어처럼 배치표가 배점을 정한 과목은 배치표가 우선한다.
- 배점은 학생 PDF 문항 끝에 `(3.5점)` 형식으로 표시한다(조판 규칙 그대로).

## 15. TIME BUDGET — 풀이 시간 예산
`exam_minutes`(시험 시간)를 프로필에 적는다. 학교 공지에 시험 시간이 없으면 사용자에게 받은 값을 쓰고, 값이 없으면 이 판정은 하지 않고 `TIME_BUDGET_UNCHECKED`(경고)로 남긴다. 시험 시간을 추정으로 채우지 않는다.

ARC 내부 추정 시간(구조 보정값이며 실측이 아니다):
| EXPECTED_TIME_CLASS | 선택형 | 서술형 |
|---|---|---|
| SHORT | 1.0분 | 2.0분 |
| STANDARD | 2.0분 | 3.5분 |
| LONG | 3.5분 | 5.0분 |

판정:
- 합계 > `exam_minutes` × 0.90 → `TIME_BUDGET_OVER` (OMR 마킹·검토 시간 10% 확보)
- 합계 < `exam_minutes` × 0.60 → `TIME_BUDGET_UNDER` (실제 시험보다 시간 압박이 너무 약함)
- V1.1 §7의 LONG 3연속 금지는 그대로 유지한다.

## 16. CONSTRUCTED RESPONSE — 서술형 채점 기준
서술형은 실제 시험 배점의 10~20%다. 선택형만큼 엄격하게 잠근다. 각 서술형:

| 필드 | 규칙 |
|---|---|
| `points` | 공지 서술형 배점 안에서 배분 |
| `conditions` | 글자 수·필수 어휘·문장 수·형식. 조건이 2개 이상이면 번호를 붙인다 |
| `model_answer` | 모범 답안 1개 |
| `scoring_elements` | 요소별 `element` + `points`. 합 = `points` |
| `partial_credit` | 부분 점수 규칙 |
| `deductions` | 감점 규칙(조건 위반, 맞춤법, 어형 등). 없으면 "없음"이라고 적는다 |
| `accepted_variants` | 인정 답안 |

판정:
- 필드 누락 → `CRQ_FIELD_MISSING`
- 요소 배점 합 ≠ 문항 배점 → `CRQ_ELEMENT_POINTS_MISMATCH`
- 배점 4점 이상인데 채점 요소 1개 → `CRQ_SCORING_ELEMENTS_SHORT`
- 채점 요소가 "이해했는가", "적절히" 같은 답안에서 확인 불가능한 말로만 되어 있음 → `CRQ_ELEMENT_UNOBSERVABLE`
- 서술형 정답이 같은 시험지 선택형의 정답 근거를 그대로 알려 줌 → `CRQ_LEAKS_MCQ_KEY` (검수자 판정)

서술형 과업은 과목 MASTER와 유형 라이브러리(영어 CRQ-01~04 등)에서 고른다. 모범 답안은 독립 재풀이 검수자가 조건만 보고 다시 써 봤을 때 채점 요소를 모두 충족해야 한다.

## 17. JUDGMENT AXIS & ANSWER POSITION
V1.1 §9 카나리 목록의 "동일 판단축 3문항 반복"을 실행 규칙으로 옮긴다.
- 문항마다 `judgment_axis`(이 문항이 최종적으로 가르는 판단 한 줄)를 적는다.
- 같은 `judgment_axis`가 3문항 이상 → `JUDGMENT_AXIS_REPEAT` = FAIL.
- 선택형 정답 번호: 10문항 이상에서 어느 번호도 0회가 아니다(`ANSWER_POSITION_ZERO_SLOT`), 같은 번호 3연속 금지(`ANSWER_POSITION_RUN`). 분포 목표는 SET_EDITORIAL_ENGINE §3-1을 따른다.

## 18. MULTI-ROUND PARITY — 회차 간 균형
FINAL을 2회분 이상 만들면(1회·2회·3회…) 회차끼리 비교한다.
- 평균 난도 차 ≤ 0.15 (`ROUND_MEAN_LEVEL_GAP`)
- D4+D5 비율 차 ≤ 0.10 (`ROUND_D45_GAP`)
- 모든 회차가 각각 학교 앵커 tolerance 안에 있어야 한다(회차 평균만 맞추는 것 금지).
- 같은 `judgment_axis`를 두 회차가 공유하는 비율 ≤ 30% (`ROUND_AXIS_OVERLAP`). 핵심축은 겹쳐도 되지만 마지막에 가르는 판단은 회차마다 달라야 한다.
- 같은 지문 + 같은 발문 과업 조합을 다른 회차에 다시 쓰지 않는다 (`ROUND_ITEM_REUSE`, `passage_id` + `question_task_form` 기준).
- 회차 순서로 난도를 올리지 않는다. 사용자가 "점점 어렵게"를 요청한 경우에만 `round_progression: ASCENDING`으로 예외를 적는다.

실행: `python tooling/final/final_quality_gate.py round1.yaml --rounds round2.yaml round3.yaml`

## 19. V1.2 RELEASE GATE
§8의 키에 다음을 더한다.
BLUEPRINT_FIDELITY=PASS
POINTS_DESIGN=PASS
TIME_BUDGET=PASS (또는 시험 시간 미제공으로 UNCHECKED 경고)
CONSTRUCTED_RESPONSE=PASS
JUDGMENT_AXIS=PASS
ROUND_PARITY=PASS (회차 2개 이상일 때)
SCHOOL_PATTERNS=PASS (§20, 필드가 없으면 NOT_CHECKED)

하나라도 FAIL이면 FINAL_RELEASE=BLOCKED.
프로필에 `exam_blueprint`가 없으면 BLUEPRINT/POINTS/CONSTRUCTED_RESPONSE는 `NOT_CHECKED`로 보고하고 `V12_PROFILE_INCOMPLETE` 경고를 남긴다. 이 경고가 있는 FINAL은 사용자 검수 전 반드시 보고한다.

## 20. 어려운 학교 내신 기출 반영 (2026-12-04 사용자 지시: "학교 내신 기출 분석을 바탕으로 출제 규칙 바꿔줘")

근거: `quality/evidence/ARC_N_SCHOOL_EXAM_STUDY_20261204.md` (드라이브 학교 기출 국어 10, 통합과학 10, 통합사회 10, 영어 11, 한국사 9회). ARC N 게이트 §21과 같은 기준을 쓴다. FINAL은 학교 시험을 본뜨므로 이 절이 FINAL 문항 설계의 기본이다. 각 판정은 필요한 필드가 프로필에 있을 때만 돌고, 하나도 없으면 `SCHOOL_PATTERNS=NOT_CHECKED`다. 새 FINAL은 아래 필드를 모두 기록한다.

### 20-1. 무엇이 학교 시험을 어렵게 만드나
- <보기> 구조가 아니다. 정답을 확인한 통합과학 87문항 중 86%가 진술 2개 판단으로 답이 정해졌고, [상] 문항도 같았다.
- 최고 배점 문항의 재료다. 국어는 교과서 밖 자료 적용과 계산, 통합과학·통합사회는 두 단원 통합과 다단계 계산, 한국사는 "(가), (나) 시기 사이"와 연표, 영어는 학교 전용 형식이다.
- 정체 숨기기가 기본이다. 지도 A~E, (가)~(다), 갑·을, 밑줄 친 '정부'·'헌법'.

### 20-2. 배점 — 최고 배점 3문항은 D4 이상
§14의 역전 금지에 더해, 배점이 가장 높은 선택형 3문항은 D4 또는 D5다 (`POINTS_TOP_NOT_HARD`). 어려운 학교는 소수 배점을 넓게 쓴다(보인고 국어 2.0~4.9점 20단계, 잠신고 한국사 최고 4.4점은 모두 시기 사이·연표형). 배점 단계는 학교 공지와 앵커 시험을 따른다.

### 20-3. D5 문항의 재료 (`complexity_features`)
| 과목 | 하나 이상 |
|---|---|
| 국어 | `EXTERNAL_SOURCE`(교과서 밖 작품·이론을 <보기>로 적용), `DATA_COMPUTE`(지문 원리로 계산), `CROSS_COMPARE` |
| 통합과학 | `CROSS_UNIT`(두 단원 한 문항), `DATA_COMPUTE`, `CONDITION_CHANGE`("같은 시기이거나 다른 시기" 같은 조건 단서) |
| 통합사회 | `CROSS_UNIT`, `DATA_COMPUTE`(인구 피라미드·부양비·에너지 비중), `MULTI_SOURCE` |
| 한국사 | `PERIOD_BETWEEN`(시기 사이·연표 구간), `MULTI_SOURCE` |
| 영어 | `EXTERNAL_SOURCE`(교과서 밖 지문), `MULTI_SOURCE`([Article]+[Comment]), `CONDITION_CHANGE` |
어기면 `SCHOOL_TOP_ITEM_PLAIN`.

### 20-4. <보기> 조합형
`box_truth`(진술별 참·거짓)와 `option_combos`(선지 5개)를 기록한다.
- 진술 1개만 판단해서 답이 정해지면 안 된다 (`COMBO_DECIDED_TOO_EARLY`).
- 진술 1개를 판단했을 때 선지가 1개만 남으면 안 된다 (`SINGLE_STATEMENT_COLLAPSE`). 학교 기출에도 이런 실수가 5% 있지만(은광여고 2021 13번 ㄱㄷ/ㄱㄹ/ㄴㄹ/ㄱㄷㄹ/ㄴㄷㄹ) FINAL은 따라 하지 않는다.
- 선지 틀은 다양하게 쓴다. 학교는 평가원 표준 틀을 33%만 쓴다. 한 시험지 전체를 한 틀로 채우지 않는다.
- 어려움은 마지막 진술에 둔다: 정체를 밝힌 뒤 한 단계 더 판단하거나, 다른 단원의 지식으로 지우는 진술(버섯은 종속 영양).

### 20-5. 국어
- 부정 발문("적절하지 않은 것은?") 30~65% (`stem_polarity`, `KOR_NEG_STEM_OUT_OF_BAND`). 어려운 학교 국어는 38~72%(중앙값 54%).
- 고배점 선지 틀: "㉠은 ~라는 점에서 [의미]를 드러낸다"(근거는 맞고 의미만 틀림), 학생 대화형(갈래 지식 한 곳만 틀림), <보기> 설명과 "관련이 없는" 교과서 밖 작품 고르기.

### 20-6. 통합과학·통합사회·한국사 — 정체 숨기기 25% 이상
문항에 `hidden_mapping: true|false`. 10문항 이상 기록했는데 숨긴 문항이 25% 미만이면 `HIDDEN_MAPPING_SHORT`. 한국사 오답은 바로 앞·뒤 시기의 맞는 사실로 쓴다.

### 20-7. 영어 — 학교 전용 형식 (경고)
`school_format: TWO_ANSWER|NOWHERE_FIT|EN_EN_DEFINITION|GRAMMAR_CONTEXT_MIX|REFERENT_ODD`. 영어 FINAL(10문항 이상)에 하나도 없으면 `ENG_SCHOOL_FORMAT_SHORT` 경고. 앵커 학교 시험에 있는 형식을 먼저 쓴다. 서·논술형 비중이 큰 학교(이화여고 7문항 45점)는 §16 서술형 규칙으로 맞춘다.

### 20-8. 판정과 EXEC 필드
```yaml
subject: KOR                                # 프로필 최상위
items:
  - points: 4.6
    complexity_features: [EXTERNAL_SOURCE, DATA_COMPUTE]
    box_truth: [true, false, true]
    option_combos: ["ㄱ", "ㄷ", "ㄱ,ㄴ", "ㄴ,ㄷ", "ㄱ,ㄴ,ㄷ"]
    stem_polarity: NEGATIVE
    hidden_mapping: true
    school_format: GRAMMAR_CONTEXT_MIX       # ENG
```
### 20-9. 출제 토대 (2026-12-04 사용자 지시)
FINAL도 기본은 교과서·보충 학습지이고, D4·D5와 응용 문항은 드라이브 자료(다른 학교 기출, 평가원·학평, 상위 과목 개념서, 교과서 밖 지문)를 적극 써서 만든다. 판정은 `quality/ARC_GENERATION_SOURCE_POLICY_V1.0.md` §10.

`production_pipeline.py`는 번들의 이 필드들과 `subject`를 FINAL 프로필로 넘긴다. 보고 키 `SCHOOL_PATTERNS`가 FAIL이면 FINAL_RELEASE=BLOCKED.

END ARC FINAL QUALITY GATE V1.2
