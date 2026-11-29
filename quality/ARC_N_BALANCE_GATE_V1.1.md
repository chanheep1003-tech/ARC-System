# ARC N BALANCE GATE V1.1
VERSION: 1.1
DATE: 2026-11-29
STATUS: ACTIVE
BASE: ARC_N_BALANCE_GATE_V1.0 (§0~§8 유지, §9~§15 추가)
EXEC: tooling/n/n_balance_gate.py
ROLE: 모든 과목 ARC_N의 핵심문제 70~80% / 심화문제 20~30% 균형 게이트

## 0. PURPOSE
ARC_N은 실전 FINAL과 목적이 다르다.

ARC_N의 기본 목적:
1. 시험범위의 핵심 출제포인트를 빠짐없이 반복·점검
2. 학교에서 자주 묻는 대표 문제를 충분히 연습
3. 표준 적용·실수 방지
4. 마지막 20~30%에서 상위권 변별 연습

따라서 기본 세트는:
CORE_EXAM_POINT = 70~80%
ADVANCED_DISCRIMINATION = 20~30%
로 구성한다.

이 비율은 난도 D등급과 동일하지 않다.
CORE 문제도 강한 오답·대표 자료 적용으로 D3 또는 필요한 경우 D4가 될 수 있다.

ARC_FINAL에는 본 게이트의 70/30 비율을 강제하지 않는다.

## 1. CLASSIFICATION

### CORE_EXAM_POINT
다음 중 하나 이상을 직접 점검:
- 학교 학습지/보충자료의 명시 핵심
- 교과서 핵심 개념·원리·관계
- 학교 기출에서 반복되는 대표 판단축
- 학습활동의 주요 표현/자료/사례
- 시험 전 반드시 알아야 하는 기본 비교·인과·절차·해석

CORE는 단순 암기 문제만을 뜻하지 않는다.

권장 CORE 난도:
- D1~D3 중심
- 학교 특성에 따라 일부 D4 가능

### ADVANCED_DISCRIMINATION
다음과 같은 추가 변별 부담이 주된 평가목표:
- 2개 이상 자료/조건 통합
- 낯선 사례 전이
- 고매력 HALF_TRUE
- 정교한 비교·비판
- 조건 변경
- 복수 사료/그래프/도표 연결
- 다단계 정량 추론
- 반사실적/고난도 구조 조작

ADVANCED도 반드시 현재 시험범위 안에서 해결 가능해야 한다.

## 2. SET RATIO

권장:
- 10문항: CORE 7~8 / ADVANCED 2~3
- 20문항: CORE 14~16 / ADVANCED 4~6
- 24문항: CORE 17~19 / ADVANCED 5~7
- 25문항: CORE 18~20 / ADVANCED 5~7
- 30문항: CORE 21~24 / ADVANCED 6~9
- 40문항: CORE 28~32 / ADVANCED 8~12

문항수가 작아 정확한 비율이 불가능하면 가장 가까운 정수 배분을 사용한다.

기본 gate:
ARC_N_CORE_RATE >= 0.70
ARC_N_CORE_RATE <= 0.80
ARC_N_ADVANCED_RATE >= 0.20
ARC_N_ADVANCED_RATE <= 0.30

허용 예외:
- 사용자가 명시적으로 고난도/최상위/변별 전용 N제를 요청
- 실제 학교 앵커가 더 높은 변별 비율을 명확히 요구

예외여도 CORE_EXAM_AXIS coverage는 선행한다.

## 3. UNIVERSAL BLUEPRINT FIELDS
모든 ARC_N 문항:
ARC_N_LAYER:
CORE_EXAM_AXIS:
CORE_EXAM_EVIDENCE:
ADVANCED_REASONING_MECHANISM:
SCHOOL_FREQUENCY_CLASS = HIGH | MEDIUM | LOW
TARGET_DIFFICULTY:
ACTUAL_DIFFICULTY:

CORE_EXAM_POINT이면 CORE_EXAM_AXIS와 CORE_EXAM_EVIDENCE가 비어 있으면 안 된다.
ADVANCED_DISCRIMINATION이면 ADVANCED_REASONING_MECHANISM을 명시한다.

## 4. SUBJECT CORE AXES

### KOR
최소 coverage 후보:
- 주제/중심 의미
- 화자·서술자 정서/태도
- 중요 표현법과 효과
- 핵심 시어·소재·이미지 기능
- 시상/시간/서술 구조
- 비문학 중심 주장·핵심 개념
- 글의 구조/서술 방식
- 핵심 개념 관계
- 내용 일치
- 대표 사례 적용

Korean Item Engine의 더 구체적인 coverage gate가 우선한다.

### SOC
현재 요청범위 안에서 가능한 핵심축을 우선:
- 핵심 개념/정의/원칙
- 학교 학습지 명시 내용
- 사상가·관점의 핵심 주장과 차이
- 기본권/헌법/권리구제의 대표 원리·기관·절차
- 세계화/지역화의 핵심 개념과 대표 사례
- 인구 자료의 기본 판독: 비율/수/증감/연령구조/이동
- 대표 지도·그래프·표의 기본 기능
- 원인-결과/목적-수단/주장-근거의 기본 연결

심화는 위 핵심축을 낯선 사례·복수자료·HALF_TRUE로 확장한다.
C파트 X표시 제외 규칙은 항상 우선한다.

### HIS
현재 범위 안에서:
- 핵심 사건/정책의 의미
- 인물·단체·활동 연결
- 사건 선후관계
- 배경/원인
- 결과/영향
- 핵심 사료의 주체·시기·맥락
- 대표 지도/연표/신문/사진 해석
- 유사 사건·단체의 기본 구분

심화:
- 복수 사료 연결
- 연표+인물+단체 교차
- 원인과 결과 복합 연결
- 비슷한 계열/정책의 HALF_TRUE 구분

### SCI
현재 잠긴 시험범위 안에서:
- 핵심 개념/정의
- 핵심 원리·보존관계
- 대표 반응/현상
- 기본 실험·관찰 결과
- 대표 그래프/표/입자모형 판독
- 정성적 변화 방향
- 범위 내 기본 정량관계
- 원인/결과 및 조건 변화

현재 midterm sprint에서는 산화환원만 사용한다.
비산화환원 내용은 본 gate를 이유로 재유입하지 않는다.

심화:
- 복수조건 변화
- 실험+입자/그래프 연결
- 정성+정량 통합
- 순차 투입/전후 상태 비교
- 고매력 수치·보존 HALF_TRUE

### AI
현재 범위 안에서:
- 핵심 용어/개념
- 알고리즘/절차의 기본 순서
- 코드·의사코드 기본 해석
- 데이터 전처리/시각화의 목적
- 출력 결과 해석
- 상관/인과 등 핵심 구분
- 대표 사례 적용

심화:
- 다단계 실행 추적
- 조건 변경
- 데이터→시각화→해석 연결
- 코드 결과와 개념의 복합 판단

현재 sprint에서 AI가 비활성화되어 있으면 활성 제품 우선순위를 변경하지 않는다.

## 5. CORE QUALITY RULE
CORE 70~80%를 쉬운 문제로 채워 비율만 맞추는 것을 금지한다.

CORE 문항도:
- 정답 유일
- 범위 근거 명확
- 오답 최소 1~2개가 실제 혼동축 기반
- D3 이상은 universal distractor gate 적용
- 학교자료/교과서의 핵심을 정확히 점검
- 같은 개념의 단순 반복 금지

다음은 CORE로 카운트하지 않는다:
- 작품명/용어만 알아도 푸는 라벨 문제의 반복
- 선지가 너무 명백해 실질 1~2지선다인 문항
- 같은 정의를 문장만 바꿔 반복
- 핵심축과 무관한 지엽 사실

## 6. ADVANCED QUALITY RULE
ADVANCED는 어렵게 보이기 위한 문항이 아니다.

금지:
- 범위 밖 필수지식
- 불필요한 장문
- 조건 부족
- 지나친 계산노동
- 애매한 표현
- 절대어 하나로 제거되는 오답
- 낯선 소재만 넣고 추론 부담은 없는 가짜 고난도

ADVANCED는 최소 하나:
- 2단계 이상 추론
- 복수 근거/조건 통합
- strong distractor 2개 이상
- 실제 비교/적용/자료통합

을 가져야 한다.

## 7. SET RELEASE GATE
ARC_N_BALANCE_GATE=PASS 조건:
- CORE/ADVANCED 비율 기본 범위 충족
- 과목별 CORE_EXAM_AXIS coverage 누락 없음
- CORE를 단순암기형으로만 채우지 않음
- ADVANCED가 범위 밖 지식에 의존하지 않음
- 정답/오답 품질 gate 통과
- 학교자료 우선순위 유지
- semantic duplicate 없음

REVISE:
- CORE 65~69% 또는 81~85%
- 핵심축 한두 개가 비었지만 재설계 가능
- ADVANCED 과다/부족이 소수 문항 교체로 수정 가능

FAIL:
- CORE <65% without explicit high-difficulty override
- 핵심 범위가 반복적으로 누락
- 심화문제가 세트의 주력을 차지
- 비율을 맞추기 위해 약한 기본문항을 대량 생성
- 범위 밖 지식이 심화 난도의 원인

## 8. REPORT
세트마다 내부 기록:
ARC_N_CORE_COUNT
ARC_N_ADVANCED_COUNT
ARC_N_CORE_RATE
ARC_N_ADVANCED_RATE
CORE_AXIS_DISTRIBUTION
CORE_AXIS_MISSING
ADVANCED_MECHANISM_DISTRIBUTION
DIFFICULTY_DISTRIBUTION
BALANCE_OVERRIDE_REASON
ARC_N_BALANCE_GATE

학생 PDF에는 노출하지 않는다.


---

## 9. V1.1 변경 요약 (2026-11-29 사용자 지시: "N 출제 규칙 업그레이드")
V1.0은 핵심/심화 비율만 잠갔다. V1.1은 다음 다섯 가지를 추가로 잠근다.
1. 전 과목 N° 수준 사다리(§10) — 국어 V1~V6 밖의 과목에도 수준 선택지를 준다.
2. 난도 단일화 금지(§11) — 한 난도가 세트를 지배하면 학습 사다리가 아니다. (2026-11-13 영어 N기출 1차 피드백: D3 78%, "쉽다")
3. 세트 안 흐름(§12) — 기본 → 표준 → 심화 순서로 올라가되 기계적 몰림은 금지.
4. 핵심축 각도 변주(§13) — 같은 핵심축을 같은 과업으로 반복하지 않는다.
5. 서답형 설계(§14) — 단원 세트마다 서답형 1문항의 채점 요소를 잠근다.

§0~§8 규칙은 그대로 유효하며, 충돌하면 §9 이후가 우선한다.

## 10. N° LEVEL LADDER — 전 과목

국어(KOR)는 `quality/korean/ARC_KOR_V1_V6_LEVEL_POLICY_V1.2.md`의 V1~V6을 그대로 쓴다. 이 절은 국어 버전을 바꾸지 않는다.

영어·사회·과학(ENG/SOC/SCI)은 `N_LEVEL`을 둔다. 지정하지 않으면 `STANDARD`.

| N_LEVEL | 이름 | 목표 | D1 | D2 | D3 | D4 | D5 | 심화 비율 |
|---|---|---|---|---|---|---|---|---|
| BASIC | 기본 다지기 | 범위 핵심을 빠짐없이, 표준 적용 위주 | 0~15% | 30~45% | 30~45% | 5~15% | 0% | 20~25% |
| STANDARD | 표준 | 핵심 반복 + 마지막 20~30% 변별 | 0~10% | 25~35% | 35~45% | 15~25% | 0~5% | 20~30% |
| TOP | 최상위 변별 | 복수 근거·조건 변경·고매력 HALF_TRUE | 0% | 10~20% | 35~50% | 25~40% | 5~10% | 30~40% |

- 표의 비율은 선택형 기준이다. 서답형은 따로 센다.
- 문항 수가 작아 경계값을 정확히 맞출 수 없으면 경계에서 1문항까지 벗어나도 PASS로 본다(`LEVEL_BAND_SLACK = 1 item`).
- TOP은 §2의 "명시적 고난도 요청" 예외로 취급한다. 심화 30~40%를 허용하되 CORE_EXAM_AXIS coverage는 그대로 선행한다.
- 사용자가 "어렵게", "최상위", "변별"을 말하면 TOP, "기초", "개념 확인"을 말하면 BASIC으로 계획 카드에 적는다.

## 11. DIFFICULTY MONOCULTURE 금지

선택형 10문항 이상인 세트에서:
- 어느 한 난도(D1~D5)도 60%를 넘으면 `DIFFICULTY_MONOCULTURE` = FAIL.
- 사용한 난도 등급이 3개 미만이면 `DIFFICULTY_RANGE_NARROW` = FAIL.

이유: N°은 사다리다. D3만 70~80%이면 학생이 "기본은 되는데 변별이 안 되는" 상태를 확인할 수 없다.
수정 방향: D3 일부를 D4로 올릴 때는 §6 규칙을 따른다(근거 1단계 추가, near-miss 오답 1개 강화). 장문·지엽으로 올리지 않는다.

## 12. SET FLOW — 세트 안 흐름

단원 세트(또는 문항 수 10 이상 세트)에서:
- 첫 문항은 D4/D5나 ADVANCED가 아니다. (`SET_OPENS_WITH_ADVANCED`)
- ADVANCED 문항의 60% 이상은 세트 후반 절반에 둔다. (`ADVANCED_FRONT_LOADED`)
- 다만 ADVANCED를 마지막 연속 구간에만 몰지 않는다. ADVANCED가 3개 이상이면 그중 1개 이상은 마지막 3문항 바깥에 둔다. (`ADVANCED_TAIL_ONLY`) — SET_EDITORIAL_ENGINE "D4/D5가 끝부분에 기계적으로만 몰림"과 같은 취지.
- D4 이상 3문항이 연속하지 않는다. (`HARD_RUN`)

## 13. CORE AXIS ANGLE VARIATION — 핵심축 각도 변주

핵심축 하나를 여러 번 묻는 것은 허용한다. 같은 각도로 묻는 것은 금지한다.

각 문항에 `QUESTION_TASK_FORM`(SET_EDITORIAL_ENGINE §3-2 분류)을 기록한다.
- 같은 `CORE_EXAM_AXIS` + 같은 `QUESTION_TASK_FORM` 조합은 세트에서 2문항까지. 3문항 이상이면 `AXIS_ANGLE_REPEAT` = FAIL.
- 한 핵심축이 3문항 이상 나오면 최소 2가지 각도를 쓴다. 권장 각도:
  1. 정의·원리 확인 (SINGLE_BEST_STATEMENT)
  2. 낯선 사례 적용 (CASE_APPLICATION)
  3. 비교·구분 (COMPARISON_MATRIX / PAIR_MATCH)
  4. 오개념 교정 (ERROR_CORRECTION)
  5. 자료 판독 (DATA_INFERENCE)
  6. 조건 변경 (CONDITION_CHANGE)
- ADVANCED 문항은 `ADVANCED_BASE_AXIS`(확장하는 핵심축)를 적는다. 그 축을 점검하는 CORE 문항이 세트 안에 1개 이상 있어야 한다. 없으면 `ADVANCED_ORPHAN` = FAIL. 심화는 세트 안에서 배운 축을 확장해야지, 혼자 떨어진 고난도 문항이면 안 된다.

## 14. 서답형 설계 (ARC N°)

국어 단원 세트(선택형 11 + 서답형 1), 영어 서답형 10, 사회·과학 단원 세트의 서답형은 다음을 모두 가진다.

| 필드 | 내용 |
|---|---|
| `points` | 배점 |
| `conditions` | 답안 조건(글자 수, 반드시 쓸 단어, 문장 수, 형식). 학생이 읽고 바로 이해할 수 있게 |
| `model_answer` | 모범 답안 1개 |
| `scoring_elements` | 채점 요소 목록. 요소마다 `element`(무엇을 써야 하는지)와 `points` |
| `partial_credit` | 부분 점수 규칙(예: 단어는 맞고 어형이 틀리면 절반) |
| `accepted_variants` | 인정 답안(동의어·어순 변형) |

규칙:
- `scoring_elements`의 배점 합 = `points`. 다르면 `CR_ELEMENT_POINTS_MISMATCH`.
- 배점 4점 이상 서답형은 채점 요소 2개 이상. (`CR_SCORING_ELEMENTS_SHORT`)
- 채점 요소는 "~을 이해했는가"가 아니라 답안에서 확인할 수 있는 말로 쓴다. (예: "'예사소리'와 '된소리'를 모두 쓰고 둘을 받침 조건으로 구분")
- 단답형은 정답이 하나로 정해지거나 인정 답안을 모두 적는다.
- 서답형이 선택형의 정답을 알려 주지 않는다(같은 세트 안 정답 누출 금지, `CR_LEAKS_MCQ_KEY`는 검수자 판정).

## 15. GATE EXEC 필드 (tooling/n/n_balance_gate.py)

입력 프로필:
```yaml
product_mode: ARC_N
subject: ENG        # KOR이면 N_LEVEL 대신 국어 버전 정책을 따른다
n_level: STANDARD   # BASIC | STANDARD | TOP (생략 시 STANDARD)
items:
  - item_id: N-001
    format: MCQ      # MCQ | CR
    arc_n_layer: CORE_EXAM_POINT   # | ADVANCED_DISCRIMINATION
    core_exam_axis: "..."
    core_exam_evidence: "..."
    advanced_reasoning_mechanism: ""  # ADVANCED면 필수
    advanced_base_axis: ""            # ADVANCED면 필수
    question_task_form: CASE_APPLICATION
    actual_difficulty: D3
  - item_id: N-012
    format: CR
    points: 5
    conditions: "..."
    model_answer: "..."
    scoring_elements: [{element: "...", points: 3}, {element: "...", points: 2}]
    partial_credit: "..."
```

출력 판정 키: `ARC_N_BALANCE_GATE`, `ARC_N_LEVEL_BAND`, `ARC_N_SET_FLOW`, `ARC_N_AXIS_VARIATION`, `ARC_N_CONSTRUCTED_RESPONSE`.
하나라도 FAIL이면 `ARC_N_RELEASE = BLOCKED`.

학생 PDF에는 노출하지 않는다.

END ARC N BALANCE GATE V1.1
