# ARC N BALANCE GATE V1.1
VERSION: 1.1
DATE: 2026-11-29
STATUS: ACTIVE
BASE: ARC_N_BALANCE_GATE_V1.0 (§0~§8 유지, §9~§19 추가)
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

## 16. OPTION COMPETITIVENESS — 선지 경쟁력 세부 규칙 (2026-12-04 사용자 지시: "선지 경쟁력이 부족하고 문제가 단순하다")

### 16-0. 진단 근거
2026-11-29 롤스·노직 심화 30제(v2)에서 확인한 약점:
- 정답이 제시문 마지막 문장을 거의 그대로 옮긴 문장이었다(1번 ⑤). 제시문과 선지를 대조만 해도 답이 나온다.
- 오답 하나가 제시문 문장을 정면으로 뒤집었다(1번 ④ "가치관은 알지만" ↔ 제시문 "가치관을 알지 못하는"). 읽자마자 지워진다.
- 보기의 참 진술이 제시문 문장의 복사였다(2번 ㄷ "빈부 격차는 문제가 되지 않는다").
- 한 문항의 오답 4개가 같은 오류축이었다(7번: 평등·총합·격차·격차 = 모두 "롤스의 기준이 최하층이 아니라는 착각"). 이 착각 하나만 깨면 4개가 동시에 지워진다.
- D4로 표시했지만 사상가 판별 1단계 + 진술 대조 1단계로 끝나는 문항이 많았다.

### 16-1. 정답 선지 규칙
- **KEY_ECHOES_STIMULUS 금지:** 정답 선지(보기형은 참 진술)가 제시문·자료의 한 문장을 단어만 바꿔 옮긴 것이면 안 된다. 정답은 제시문에서 한 단계 이상 **변환**되어야 한다: (a) 제시문에 없지만 범위 교과서에 있는 그 사상가의 다른 주장, (b) 제시문 주장을 낯선 사례에 적용한 결과, (c) 두 주장을 연결한 결론, (d) 자료 수치를 계산·비교한 결과.
  - 실행 기준 1: 정답 선지와 제시문 각 문장의 글자 2-gram 겹침(Jaccard)이 0.45 이상이면 FAIL. (롤스·노직 1번 ⑤ = 0.58로 걸림, 3번 ② = 0.23으로 통과)
  - 실행 기준 2: 글자는 달라도 뜻이 같은 복사(2번 ㄷ처럼)는 겹침 계산으로 못 잡는다. 그래서 D3 이상 문항은 `key_transform`에 (a)~(d) 중 무엇인지 적어야 하고, 비어 있으면 FAIL(`KEY_TRANSFORM_MISSING`). 독립 검수자는 이 기록이 실제와 맞는지 확인한다.
- 정답이 오답보다 "교과서 문장다운" 완결 문장이면 안 된다(FINAL §4와 같은 기준을 N°에도 적용).

### 16-2. 오답 선지 규칙
- **STIMULUS_CONTRADICTION_GIVEAWAY 금지:** 제시문에 적힌 문장을 정면으로 부정해 만든 오답은 "즉시 제거" 선지로 센다. D3 이상 문항에서 이런 선지는 최대 1개.
- **오류축 분산:** 오답 4개(보기형은 거짓 진술 전부)에 각각 `error_axis`를 붙인다(distractor engine의 축: SCOPE_SHIFT, CONDITION_SWAP, CAUSE_EFFECT_SWAP, SUBJECT_SWAP, TIME_ORDER, RELATION_SWAP, DEFINITION_DRIFT, HALF_TRUE, FOCUS_SHIFT). 한 문항 안에서
  - 같은 축은 최대 2개 (`DISTRACTOR_AXIS_CLONE`)
  - 서로 다른 축은 최소 3개 (`DISTRACTOR_AXIS_NARROW`)
- **매력도 등급:** 오답마다 `attractiveness`를 HIGH / MID / LOW로 적는다.
  - HIGH: 앞부분이 사실이고(TRUE_KERNEL) 결정적 조건 하나만 틀림, 또는 다른 사상가·개념의 맞는 주장을 옮겨 붙임. 학생이 근거로 돌아가야 지울 수 있음.
  - MID: 범위 지식 한 개를 떠올리면 지워짐.
  - LOW: 제시문만 읽어도 지워짐, 극단어로 지워짐, 범위와 무관.
  - D3: HIGH ≥ 1, LOW ≤ 1 / D4·D5: HIGH ≥ 2, LOW = 0 (`DISTRACTOR_ATTRACTIVENESS_SHORT`)
- **제시문 밖 근거:** D3 이상 문항은 오답 중 최소 1개가, D4 이상은 최소 2개가 "제시문에 없는 범위 지식"으로만 지워져야 한다(`needs_scope_knowledge: true`). 제시문 대조만으로 모든 오답이 지워지면 실제로는 독해 문제다.
- **SECOND_BEST 기록:** 모든 D3+ 문항에 가장 매력적인 오답 번호와 한 줄 반박을 적는다(FINAL §5와 같은 방식).

### 16-3. 조합형(ㄱㄴㄷㄹ) 추가 규칙
- 참 진술도 16-1의 복사 금지를 지킨다.
- 조합 구조 기준은 20-2(평가원·학평 실측 재보정)를 따른다. 근접 조합은 권장(WARN)이고, 진술 하나로 선지가 1개만 남는 구조는 금지다(`SINGLE_STATEMENT_COLLAPSE`).

## 17. ITEM COMPLEXITY — 문항 복잡도 세부 규칙

### 17-1. 복잡도 요소
문항마다 `complexity_features`에 아래 중 해당하는 것을 적는다.

| 코드 | 내용 |
|---|---|
| MULTI_SOURCE | 사상가·자료·제시문 2개 이상을 함께 판단 |
| UNSEEN_CASE | 교과서에 없는 사례·상황에 개념 적용 |
| CONDITION_CHANGE | 조건을 바꿨을 때 결과가 어떻게 달라지는지 판단 |
| HIDDEN_KNOWLEDGE | 제시문에 없는 범위 지식이 정답 결정에 필요 |
| DATA_COMPUTE | 표·그래프 수치를 계산·비교해야 함 |
| IDENTIFY_THEN_APPLY | 제시문 주체(사상가·사건·작품)를 먼저 판별해야 하고, 판별 후 추가 판단이 있음 |
| CROSS_COMPARE | 두 대상의 공통점·차이점을 동시에 판정 (질문 표, 벤다이어그램 등) |
| NEAR_MISS_COMBO | 조합형에서 근접 조합 2개 이상 |

### 17-2. 난도별 최소 요구
- D3: 요소 1개 이상
- D4: 요소 2개 이상, 그중 1개는 HIDDEN_KNOWLEDGE · UNSEEN_CASE · CONDITION_CHANGE · DATA_COMPUTE 중 하나 (`FAKE_D4_COMPLEXITY`)
- D5: 요소 3개 이상, `reasoning_steps` ≥ 3
- 요소가 IDENTIFY_THEN_APPLY 하나뿐인 문항은 최대 D2로 재분류한다. "누구인지 알아보고 그 사람 말을 고르는" 문항은 판별 1단계다.

### 17-3. 세트 단위 요구
- ADVANCED 문항의 60% 이상은 요소 2개 이상.
- "단일 제시문 + 옳은 것 고르기 + 요소 1개 이하" 문항은 세트의 30% 이하 (`SIMPLE_ITEM_OVERUSE`).
- 심화·킬러·TOP 세트(사용자가 "심화", "킬러", "최상위", "1등급"을 말한 세트)는 D4+ 문항의 70% 이상이 MULTI_SOURCE·UNSEEN_CASE·CONDITION_CHANGE 중 하나를 포함한다 (`ADVANCED_SET_TOO_SIMPLE`).

### 17-4. 단순한 문항을 고치는 방법 (우선순위)
1. 정답을 제시문 밖 범위 지식으로 바꾼다(HIDDEN_KNOWLEDGE).
2. 제시문 하나를 두 사상가·두 자료 비교로 바꾼다(MULTI_SOURCE / CROSS_COMPARE).
3. 교과서 사례를 낯선 사례로 바꾼다(UNSEEN_CASE).
4. "만약 ~라면" 조건을 하나 더한다(CONDITION_CHANGE).
금지: 제시문을 길게 늘리기, 범위 밖 사상가 추가, 말장난, 극단어 함정.

## 18. GATE EXEC 필드 추가 (16~17절)
```yaml
  - item_id: N-007
    stimulus_text: "제시문 원문"      # 16-1 겹침 계산용 (자료형이면 텍스트 부분)
    key_text: "정답 선지(또는 참 진술들) 원문"
    key_transform: HIDDEN_KNOWLEDGE   # (a) HIDDEN_KNOWLEDGE | (b) UNSEEN_CASE | (c) LINKED_CONCLUSION | (d) DATA_RESULT
    complexity_features: [MULTI_SOURCE, HIDDEN_KNOWLEDGE]
    reasoning_steps: 2
    second_best_option: 3
    second_best_refutation: "..."
    combo_near_miss_count: 2          # 조합형일 때만
    distractors:
      - {option: 1, error_axis: HALF_TRUE, attractiveness: HIGH, needs_scope_knowledge: true, contradicts_stimulus_text: false}
      - ...
```
`set_intent: ADVANCED`(심화·킬러·최상위 세트)를 프로필 최상단에 적으면 17-3 마지막 규칙이 켜진다.
판정 키 추가: `ARC_N_OPTION_COMPETITIVENESS`, `ARC_N_ITEM_COMPLEXITY`.

## 19. <보기> 조합형 — 선지 사이 고민 설계 (2026-12-04 사용자 지시: "보기 문제는 답이 딱 떨어지는 느낌, 선지 간에 최대한 고민하게")

### 19-0. 진단 근거 (롤스·노직 심화 30제 v2, 보기형 14문항)
- 14문항 중 13문항이 진술 4개 가운데 **2개만 판단하면 답이 하나로 정해졌다.** 8번은 1개만 알아도 정해졌다.
- 14문항 중 9문항은 정답 조합과 진술 하나만 다른 "근접 조합"이 0개였다.
- 9문항이 선지를 ㄱㄴ / ㄱㄷ / ㄴㄷ / ㄴㄹ / ㄷㄹ 같은 2개 조합 고정틀로만 만들었다. 정답도 늘 2개 조합이라 "둘만 고르면 된다"는 것이 처음부터 보인다.

### 19-1. 판단 필요 진술 수 (DECISIVE STATEMENTS)
학생이 운 좋게 가장 유리한 진술만 골라 판단해도 답이 정해지려면 최소 몇 개를 판단해야 하는지 센다(`decisive_statement_count`, 게이트가 선지 조합에서 계산).
- **2026-12-04 재보정(20-2):** 평가원·학평 <보기> 178문항은 전부 이 값이 2였다. 그래서 "3개 이상" 요구는 실제 시험보다 인위적인 구조를 강요한다. 기준은 **모든 난도에서 2 이상**, D5 + 진술 4개 이상이면 3 이상이다 (`COMBO_DECIDED_TOO_EARLY`).
- 고민의 깊이는 판단 개수가 아니라 **판단해야 하는 진술이 어려운가**로 만든다 → 20-3 진술 사다리.

### 19-2. 선지 조합 짜는 법
1. **근접 조합:** 정답 조합과 진술 1개만 다른 선지는 D3+에서 1개 이상 권장(WARN `COMBO_NEAR_MISS_SHORT`). 학평 통합사회 2개 조합 틀은 근접 조합이 0개인데도 변별이 된다.
2. **진술 분포:** 모든 선지에 들어가거나 어느 선지에도 없는 진술은 판단할 필요가 없는 진술이다 (`COMBO_STATEMENT_DEAD`).
3. **진술 하나로 무너지지 않기:** 어떤 진술 1개를 판단해도 선지가 2개 이상 남는다 (`SINGLE_STATEMENT_COLLAPSE`, 실측 100%).
4. **틀 자체는 허용, 한 가지 틀 독점은 금지:** ㄱㄴ/ㄱㄷ/ㄴㄷ/ㄴㄹ/ㄷㄹ(통합사회 78%), ㄱ/ㄷ/ㄱㄴ/ㄴㄷ/ㄱㄴㄷ·ㄱ/ㄴ/ㄱㄷ/ㄴㄷ/ㄱㄴㄷ(통합과학 87%)는 평가원·학평 표준 틀이다. 다만 보기형 5문항 이상 세트에서 한 틀이 80%를 넘으면 FAIL (`COMBO_TEMPLATE_MONOTONE`). (이전 `COMBO_FIXED_TEMPLATE` 금지는 실측과 맞지 않아 폐지)
5. **정답 크기 분산(세트):** 보기형 5문항 이상에서 정답 진술 개수가 한 가지로 80% 넘게 몰리면 FAIL (`COMBO_KEY_SIZE_MONOTONE`).

### 19-3. 진술 하나하나의 고민거리
- **참 진술도 의심스럽게:** 참 진술 중 최소 1개는 "틀린 것처럼 보이는" 참이어야 한다. 예: 낯선 표현으로 바꿔 쓴 핵심 주장, 예외 조건까지 정확히 적은 진술, 두 사상가의 공통점을 묻는 진술. `true_doubt: HIGH`로 적는다 (`COMBO_TRUE_TOO_OBVIOUS`).
- **거짓 진술은 HALF_TRUE 우선:** 거짓 진술 중 최소 1개(D4 이상은 2개)는 앞부분이 참이고 결정적 조건만 틀린 진술이다.
- 진술 4개의 판정 난이도가 모두 같으면 안 된다. 쉬운 진술 1개 + 중간 1~2개 + 어려운 1~2개로 짓고, 어려운 진술이 정답을 가르는 자리에 오게 한다.
- 극단어("반드시", "오직", "모든")로 거짓을 만들지 않는다. 극단어가 들어간 진술은 참인 경우도 섞는다.

### 19-4. GATE EXEC 필드
```yaml
    box_truth: [true, false, true, true]      # ㄱ~ㄹ 진술의 참/거짓
    option_combos: ["ㄱ, ㄴ", "ㄱ, ㄷ", "ㄴ, ㄹ", "ㄱ, ㄷ, ㄹ", "ㄴ, ㄷ, ㄹ"]
    easiest_statement: "ㄱ"
    true_doubt: {ㄱ: LOW, ㄷ: HIGH, ㄹ: MID}   # 참 진술별 '틀려 보이는 정도'
    statement_level: {ㄱ: EASY, ㄴ: MID, ㄷ: HARD, ㄹ: HARD}   # 20-3, D3+ 필수
```
`box_truth`와 `option_combos`가 있으면 게이트가 판단 필요 진술 수·최단 판단 경로·근접 조합·진술 분포·틀 독점을 직접 계산한다. 정답 조합은 `box_truth`에서 만들고 `answer` 번호 선지와 맞는지도 확인한다(`COMBO_KEY_MISMATCH`).
판정 키 추가: `ARC_N_COMBO_DESIGN`.

## 20. 평가원·학평 기출 근거 재보정 (2026-12-04 사용자 지시: "드라이브의 모의고사·평가원 문제를 파악해서 선지 구성, 변별력, 자연스럽고 어렵게 만드는 방식을 규칙에 반영")

근거 자료와 수치는 `quality/evidence/ARC_N_PYUNGGA_OPTION_STUDY_20261204.md`에 있다. 이 절은 16·17·19절보다 우선한다.

### 20-1. 무엇을 보았나
- 국어: 평가원 6·9월 모평 6회(2024~2026, 해설 포함), 2014 예비시행 B형, 고1 10월 학평 2회, 고2 9월 학평 1회 = 10회, 238문항.
- 통합과학: 고1 학평 8회(2025-03~2026-10, 해설 포함) + 2023-03~2025-06 모음 = 10회 이상, <보기> 160문항.
- 통합사회: 고1 학평 3회(2023-06·2025-06·2026-03) + 2028 수능 예시 + 학평 395제 문제집의 <보기> 58문항.
- 영어: 고1 9월 학평 1회(원문) + 10월 학평 지문 분석본. 한국사: 고1 3월 학평 1회. (드라이브에 평가원·학평 원본이 이것뿐이다. 마더텅 수능기출 영어·한국사는 스캔본이라 글자를 읽을 수 없었다.)

### 20-2. <보기> 조합 구조는 평가원 수준에 맞춘다
실측: 통합과학 160문항, 통합사회 18문항 모두 "최소 판단 진술 수 = 2". 진술 하나만 판단하면 선지가 2~3개 남는다(100%). 학평 통합사회는 근접 조합 0개인 2개 조합 틀을 78% 쓴다.
→ 19-1·19-2를 위처럼 재보정했다. 조합을 비틀어 억지로 3개 판단을 강요하지 않는다. 평가원 문항이 "딱 떨어지지 않는" 이유는 구조가 아니라 20-3이다.

### 20-3. 진술 사다리 — 어려운 진술을 피해 갈 수 없게 (`HARD_STATEMENT_AVOIDABLE`)
실측: 통합과학 160문항 중 122문항(76%)은 정답을 정하는 최단 경로(진술 2개)가 **모두** 마지막 진술 ㄷ을 지난다. ㄷ은 해설상 계산·자료 교차·두 그림 결합 진술이다. 학생은 ㄱ(판별)·ㄴ(적용)을 알아도 ㄷ을 판단하지 않으면 답을 못 고른다.
- D3+ 보기형은 진술마다 `statement_level`을 적는다: EASY(개념 재생·판별) / MID(개념 적용) / HARD(자료 계산, 두 자료 교차, 낯선 사례, 조건 변경, 범위 지식).
- **정답을 정하는 모든 최단 판단 경로에 HARD 진술이 1개 이상** 있어야 한다. EASY 진술 2개로 답이 나오면 FAIL. 롤스·노직 v2의 "딱 떨어짐"은 바로 이 경우였다.
- D4+는 EASY 진술 최대 1개.
- 통합과학식 진술 배치: ㄱ 판별(㉠은 ~이다) → ㄴ 관계 적용 → ㄷ 수치·비교·교차. 사회는 ㄱ~ㄹ 중 HARD 2개를 서로 다른 최단 경로에 놓는다(예: 2개 조합 틀에서 정답이 ㄴㄷ이면 경로는 ㄱㄹ과 ㄴㄷ이므로 ㄷ과 ㄹ을 HARD로).
- **참·거짓 비율(세트):** 보기 진술 중 참이 40~75% (실측 과학 62%, 사회 52%). "애매하면 거짓"이 통하지 않게 한다 (`COMBO_TRUTH_SKEW`). 정답이 ㄱㄴㄷ(전부 참)인 문항도 실측 20% 있다. 피하지 않는다.

### 20-4. 정체 숨기기 (HIDDEN MAPPING)
실측: 통합과학 문항의 32%가 "㉠은 X와 Y 중 하나이다", "(가)~(다)는 ~을 순서 없이 나타낸 것", "A~C는 각각 기업·정부·시민 단체 중 하나"처럼 정체를 숨긴다. 통합사회는 사상가를 이름 없이 갑·을로 내고, 선지를 "B와 달리 C는", "갑과 을:"로 묻는다.
- 문항에 `hidden_mapping: true|false`를 적는다. SCI·SOC 10문항 이상 세트는 25% 이상 (`HIDDEN_MAPPING_SHORT`).
- 숨긴 정체는 반드시 **풀이 중간 단계**여야 한다. 정체만 맞히면 끝나는 문항은 17-2에 따라 D2다.
- 정체를 밝히는 단서는 둘 이상의 정보를 합쳐야 나온다(예: 스펙트럼 위치 + 핵 생성 과정 → ㉠ = 헬륨).

### 20-5. 근거는 맞고 연결이 틀린 오답 (PREMISE_INFERENCE)
실측: 평가원 국어 3점 문항(238문항 중 55개)의 <보기> 적용형 선지는 "‘[보기의 정확한 인용]’을 고려하면, (가)의 [대상]은 [판단]이다/~겠군" 한 틀이다. 오답도 인용 부분은 정확하고, 틀린 곳은 연결(판단)이다. 예: 2027학년도 9월 모평(2026년 9월 시행) 8번 정답 ③ "‘전형적’을 종의 대표적 구성원의 특징이라고 한 점을 고려하면 ... 인간 종 전체의 특징이다"는 인용은 맞고 '대표 → 전체'로 범위만 넓혔다. 13번 정답 ① "스위치가 계속 온 되어 있으면 ... 5 V까지 점점 높아지겠군"은 조건을 바꾼 뒤(CONDITION_CHANGE) 그럴듯한 직관으로 결론을 냈지만, '변동 없는 전압은 변압기를 지나지 못한다'는 4문단 원리를 어겼다. 같은 문항의 참 선지 ④는 낯선 수치(출력 4.5 V < 기준 5 V)로 '오프 시간이 줄어든다'는 방향 판단을 요구해 오히려 틀려 보이는 참이다.
- D4+ 적용·추론형은 `option_form: PREMISE_INFERENCE`로 만들고, 오답마다 `error_locus: PREMISE|LINK`를 적는다. LINK 오답이 2개 이상 (`LINK_ERROR_SHORT`).
- 5개 선지는 같은 문장 틀을 쓴다. 정답만 문장 구조가 다르거나 더 길면 안 된다.

### 20-6. 오답이 제시문 말을 더 많이 가져간다 (`KEY_IS_MAX_ECHO`)
실측: 고1 9월 학평 영어 빈칸 32번은 오답 ④ "breaks down natural chemicals"가 지문 단어를 3/4 가져가고 정답 ③은 1/2이다. 제목 24번도 정답이 오답보다 지문 단어를 적게 쓴다. 국어 해설의 오답 설명도 "지문의 표현을 가져왔지만 관계가 다르다"가 중심이다.
- D3+ 문항에 `option_texts`(5개)와 `stimulus_text`가 있으면 게이트가 선지별 제시문 겹침을 계산한다. 정답이 겹침 최댓값이면 FAIL.
- 즉, 제시문 표현은 **오답**에 심고 정답은 바꿔 말한다(16-1과 짝).

### 20-7. 오답은 반증할 수 있어야 한다 (`DISTRACTOR_UNREFUTABLE`)
실측: 평가원 국어 해설 6회분의 [오답피하기]에서 "알 수 없다 / 언급되지 않았다"로 지운 오답은 8번뿐이다. 나머지는 지문의 특정 문단과 **정면으로 어긋나거나**(비교 방향, 조건, 인과, 대상) **범위를 넘는다**.
- 오답마다 `refute_type: CONTRADICTED | OVERREACH | NOT_STATED`를 적는다. 세트 전체에서 NOT_STATED가 15% 초과면 FAIL.
- 해설(SECOND_BEST 반박 포함)은 "몇 문단 / 어느 자료의 어느 값과 어긋난다"로 쓴다.

### 20-8. 과목별 오답 축 추가
error_axis에 다음 3개를 추가한다.
- `DIRECTION_FLIP`: 크다↔작다, 많다↔적다, 증가↔감소, 흡수↔방출 (통합과학 해설 오답의 가장 흔한 형태. 예: 2026 10월 학평 4번 ㄷ '자유 전자는 플라스틱 렌즈가 금속 전극보다 많다').
- `NUMERIC_SLIP`: 계산 한 단계를 빠뜨린 값(충격량 3 N·s vs 6 N·s, 가짓수 1 vs 2).
- `MISCONCEPTION`: 학생이 실제로 갖는 오개념(‘℃는 SI 기본 단위’, 원자시계보다 모래시계가 정밀). 과목 오개념 표는 skills/arc-distractor-engine에 둔다.

### 20-9. 세트 겉모양 균형
- 정답 번호: 10문항 이상이면 번호마다 12~28% (평가원 국어 15.5~20.2%) (`ANSWER_POSITION_SKEW`).
- 정답이 가장 긴 선지인 문항 35% 이하 (평가원 국어 29%) (`KEY_LONGEST_BIAS`, `option_texts`가 있을 때).
- 국어 부정 발문("적절하지 않은 것은?") 30~65% (평가원 국어 36~48%, 21-5에서 내신 기준으로 넓힘). 문항에 `stem_polarity: POSITIVE|NEGATIVE` (`KOR_NEG_STEM_OUT_OF_BAND`).

### 20-10. 자연스럽고 어렵게 — 평가원식 난도 올리는 순서
1. 정체를 숨기고(20-4) 그 정체를 쓰는 다음 단계를 HARD 진술로 둔다(20-3).
2. 자료는 두 개를 겹친다: (가) 그림 + (나) 표, 갑·을 두 입장. HARD 진술은 두 자료를 함께 봐야 판정된다.
3. 정답은 바꿔 말하고(16-1), 제시문 표현은 오답에 심는다(20-6).
4. 오답은 근거 인용을 정확히 하고 연결 한 곳만 틀린다(20-5): 범위 확대(대표→전체), 방향 뒤집기, 조건 바꾸기, 대상 바꾸기.
5. 참 진술 하나는 낯선 표현이나 예외 조건으로 틀려 보이게 쓴다(19-3).
금지: 지문 길이 늘리기, 극단어 함정, 범위 밖 지식, "언급 없음"에 기댄 오답.

### 20-11. GATE EXEC 필드 추가
```yaml
    hidden_mapping: true                     # 20-4
    stem_polarity: NEGATIVE                  # 20-9 (KOR)
    option_texts: ["...", "...", "...", "...", "..."]   # 20-6, 20-9
    option_form: PREMISE_INFERENCE           # 20-5 (D4+ 적용·추론형)
    statement_level: {ㄱ: EASY, ㄴ: MID, ㄷ: HARD}      # 20-3 (보기형 D3+)
    distractors:
      - {option: 2, error_axis: DIRECTION_FLIP, attractiveness: HIGH, needs_scope_knowledge: true,
         contradicts_stimulus_text: false, refute_type: CONTRADICTED, error_locus: LINK}
```
판정 키는 기존 `ARC_N_OPTION_COMPETITIVENESS`, `ARC_N_ITEM_COMPLEXITY`, `ARC_N_COMBO_DESIGN`에 합쳐진다.

## 21. 어려운 학교 내신 기출 근거 (2026-12-04 사용자 지시: "학교 내신 기출도 과목별로 10개씩 파악해, 어려운 학교 중심으로")

근거 자료와 수치는 `quality/evidence/ARC_N_SCHOOL_EXAM_STUDY_20261204.md`에 있다. 저장소에 학교 난도 순위가 없어서 강남·서초·송파·목동·분당권과 이름난 학교(보인·경기·경복·세화·경기여·은광여·서울사대부·이화여·잠신 등)를 먼저 골랐다. 이 절은 20절을 바꾸지 않고 내신 쪽 기준을 더한다. 20절과 다르면 이 절을 따른다(국어 부정 발문 비율).

### 21-1. 무엇을 보았나
국어 10회, 통합과학 10회, 통합사회 10회, 영어 11회, 한국사 9회(드라이브 학교 기출, 2020~2025). 글자가 있는 PDF는 바로 읽고, 스캔본은 OCR로 읽었다. 통합과학 5개교(세화·개포·경기여·서현·은광여)는 정답·난도 표시([하]~[특])가 있어 <보기> 87문항의 실제 판단 수를 계산했다.

### 21-2. <보기> 구조는 평가원과 같다 — 20-2를 그대로 둔다
- 통합과학 87문항: 최소 판단 진술 수 2가 86%, 3이 9%, 1이 5%(학교 출제 실수: 진술 하나로 답이 정해짐). 참 진술 비율 60%.
- 선지 틀은 평가원보다 다양하다(평가원 표준 두 틀은 33%뿐, ㄱ/ㄴ/ㄷ/ㄱㄴ/ㄱㄷ 등). 그래서 20-2의 "틀 독점 80% 금지"는 맞고, 틀을 고정할 이유가 없다.
- [상] 12문항 중 10문항, [특] 1문항도 판단 수는 2다. 학교도 조합 구조로 어렵게 만들지 않는다.

### 21-3. 배점이 변별을 말한다 — 높은 배점은 D4+에
어려운 학교는 배점을 소수점으로 나눈다(보인고 국어 2.0~4.9점 20단계, 잠신고 한국사 3.8~4.4점). 최고 배점 문항은 모두 그 시험의 킬러다.
- 규칙: 문항에 `points`가 있으면 최고 배점 3문항은 D4 이상이고, D4+ 평균 배점이 D1~D2 평균보다 높아야 한다 (`POINT_WEIGHT_MISMATCH`).

### 21-4. 과목별 최고 배점 문항의 재료 — D5는 이 중 하나 이상
| 과목 | 학교 최고 배점 문항에서 본 것 | 요구 특징 (`complexity_features`) |
|---|---|---|
| 국어 | 교과서 밖 자료를 <보기>로 적용(외부 비평 이론, 다른 시조 5수 대조, 용비어천가 다른 장과 중세 문법), 지문 원리로 계산(손익분기 ㉮ 값), 문학사 지식이 든 학생 대화형 선지 | `EXTERNAL_SOURCE`, `DATA_COMPUTE`, `CROSS_COMPARE` |
| 통합과학 | 두 단원을 한 문항에(생태계 구성 요소 + 3역 6계), 송전 전력 다단계 계산, "(가)와 (나)는 같은 시기이거나 다른 시기" 같은 조건 단서 | `CROSS_UNIT`, `DATA_COMPUTE`, `CONDITION_CHANGE` |
| 통합사회 | 두 단원 통합, 자료(표·그래프) 계산, 두 자료 대조 | `CROSS_UNIT`, `DATA_COMPUTE`, `MULTI_SOURCE` |
| 한국사 | "(가), (나) 시기 사이", 연표 고르기, 정체 숨긴 '정부'·'헌법'·'이 국회'(최고 4.4점이 모두 시기 사이·연표형) | `PERIOD_BETWEEN`, `MULTI_SOURCE` |
| 영어 | 교과서 지문 + 외부 지문, 요약문·조건 영작, 두 글([Article]·[Comment]) 공통 관점 | `EXTERNAL_SOURCE`, `MULTI_SOURCE`, `CONDITION_CHANGE` |
D5 문항이 이 중 하나도 없으면 `SCHOOL_TOP_ITEM_PLAIN`. `CROSS_UNIT`·`EXTERNAL_SOURCE`·`PERIOD_BETWEEN`은 D4 핵심 특징(17절)으로도 인정한다.

### 21-5. 국어 부정 발문 비율 — 30~65%
평가원 국어는 36~48%지만 어려운 학교 국어는 38~72%(중앙값 54%)다. 국어 N제는 내신 대비이므로 범위를 30~65%로 넓힌다 (`KOR_NEG_STEM_OUT_OF_BAND`).

### 21-6. 국어 고배점 선지 틀
- "㉠은 ~라는 점에서 [의미]를 드러낸다": 앞(근거)은 맞고 뒤(의미)만 틀린다. 20-5 LINK 오답의 내신판이다.
- 학생 대화형(갑식·을식…): 각 선지에 갈래 지식(향가 10구체, 고려 가요 후렴구)과 작품 대조가 같이 들어 있다. 지식 한 곳만 틀리게 쓴다.
- <보기> 설명과 "관련이 없는" 작품 고르기: 교과서 밖 작품 5개를 <보기> 기준으로 대조시킨다.

### 21-7. 영어 학교 전용 형식 — 세트에 하나 이상 (권고)
어려운 학교 영어에만 있는 형식: 어법상 혹은 문맥상 어색한 것 2개 고르기(잠실여고), 요약문 빈칸 ⓐ~ⓔ "어디에도 들어갈 수 없는 것"(서울사대부고), 문맥상 영영 뜻풀이(서울사대부고), 가리키는 대상이 다른 것(잠실여고).
- 문항에 `school_format: TWO_ANSWER|NOWHERE_FIT|EN_EN_DEFINITION|GRAMMAR_CONTEXT_MIX|REFERENT_ODD`. 영어 N 세트(10문항 이상)에 하나도 없으면 `ENG_SCHOOL_FORMAT_SHORT` (WARN). 영영 뜻풀이는 1.9.4 규칙대로 어휘 파트에서만 쓴다.

### 21-8. 학교 기출의 실수는 따라 하지 않는다
진술 하나로 답이 정해지는 <보기>(통합과학 5%, 예: 은광여고 13번 ㄱㄷ/ㄱㄹ/ㄴㄹ/ㄱㄷㄹ/ㄴㄷㄹ에서 ㄹ만 판단하면 끝), 한 시험 전체에 같은 틀 반복(한 학교 한국사 19문항 모두 ㄱ/ㄴ/ㄷ/ㄱㄷ/ㄴㄷ)은 내신에도 있지만 N제에서는 기존 규칙(`SINGLE_STATEMENT_COLLAPSE`, `COMBO_TEMPLATE_MONOTONE`)대로 막는다.

### 21-9. GATE EXEC 필드 추가
```yaml
    points: 4.6                              # 21-3 (소수 배점)
    complexity_features: [EXTERNAL_SOURCE, DATA_COMPUTE, CROSS_COMPARE]   # 21-4
    school_format: GRAMMAR_CONTEXT_MIX       # 21-7 (ENG)
```
### 21-10. 출제 토대 (2026-12-04 사용자 지시)
기본은 교과서·보충 학습지(`core_exam_evidence`, `provenance.scope_base_refs`)이고, ADVANCED_DISCRIMINATION·D4+ 문항은 드라이브 자료(다른 학교 기출, 평가원·학평, 상위 과목 개념서, 교과서 밖 지문)를 적극 써서 만든다. 규칙과 판정은 `quality/ARC_GENERATION_SOURCE_POLICY_V1.0.md` §10 (`DRIVE_EXTENSION_MISSING`, `DRIVE_SCOPE_UNCHECKED`, `DRIVE_SOURCE_NARROW`).

판정 키는 기존 `ARC_N_ITEM_COMPLEXITY`(SCHOOL_TOP_ITEM_PLAIN, POINT_WEIGHT_MISMATCH)와 `ARC_N_OPTION_COMPETITIVENESS`(ENG_SCHOOL_FORMAT_SHORT)에 합쳐진다. 보고서 키는 `SCHOOL_PATTERNS`.

END ARC N BALANCE GATE V1.1
