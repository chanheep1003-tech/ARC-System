# ARC_SCOPE_LEDGER_V1.0
VERSION: 1.0
DATE: 2026-09-17
ROLE: 시험범위·개념·출제 커버리지 관리
STATUS: ACTIVE

## 0. PURPOSE
ARC N제 시스템에서 “무엇을 출제해야 하는가 / 무엇을 출제했는가 / 무엇이 비었는가”를 추적한다.
이 파일은 문제 생성 전 SCOPE PLAN과 생성 후 COVERAGE UPDATE의 기준이다.

핵심 목표:
- 시험범위 누락 방지
- 특정 개념 과다출제 방지
- 최근에 반복된 문항 구조의 재사용 억제
- ARC CORE → ARC N° → ARC FINAL 간 개념 ID 연결
- 제외 범위의 재유입 차단

## 1. SOURCE PRIORITY
범위 판정 우선순위:
1. 사용자·교사의 명시적 제외/포함 표시
2. 현재 학교 학습지·보충자료
3. 현재 시험범위 교과서
4. 해당 과목 ACTIVE MASTER
5. 공식 외부자료
6. 일반 참고자료

하위 자료는 상위 범위를 자동 확장할 수 없다.

## 2. STATUS CODES
PRIORITY:
- R = REQUIRED
- S = SUPPORTING
- C = CONDITIONAL
- X = EXCLUDED

COVERAGE:
- UNMEASURED = 아직 실출제 로그 없음
- UNDER = 목표보다 부족
- OK = 목표 범위 충족
- OVER = 최근 과다출제
- BLOCKED = 범위 제외/출제 금지

## 3. CONCEPT ID RULE
형식:
`SUBJECT-UNIT-CONCEPT`

예:
- SCI-OR-REACTIVITY
- SOC-C-RIGHTS
- KOR-PAL-INFERENCE
- HIS-COL-NATIONAL_MOVEMENT
- AI-SEARCH-BFS

같은 개념은 CORE/N°/FINAL에서 같은 CONCEPT_ID를 유지한다.

### 3-1. 두 단계 ID 연결 규칙 (2026-11-10)
이 장부의 ID와 CORE 내용 엔진의 ID는 서로 다른 단계이며 둘 다 유효하다. 형식을 섞어 쓰지 않는다.

|단계|이름|형식|예|용도|
|---|---|---|---|---|
|상위|LEDGER_AXIS_ID (이 장부의 CONCEPT_ID)|`SUBJECT-UNIT-CONCEPT`|`SCI-OR-REACTIVITY`|범위 판정, 커버리지 집계, 과다·누락 판단|
|하위|CORE_CONCEPT_ID (CORE 엔진의 CONCEPT_ID)|`ARC-{SUBJECT}-{UNIT}-{NNN}`|`ARC-SCI-OR-004`|CORE 개념 블록 1개, N°/FINAL 문항의 PRIMARY/SECONDARY 연결|

- CORE 개념 메타데이터와 N°/FINAL 문항 청사진은 `LEDGER_AXIS_ID`를 정확히 1개 기록한다. CORE_CONCEPT_ID 여러 개가 LEDGER_AXIS_ID 하나에 속할 수 있다.
- GENERATED_COUNT, RECENT_3SET_COUNT 등 커버리지 값은 LEDGER_AXIS_ID 단위로만 집계한다.
- LEDGER_AXIS_ID가 X/BLOCKED이면 그 아래 CORE_CONCEPT_ID 전체가 출제 금지다.
- 이 장부에 없는 축이 필요하면 CORE_CONCEPT_ID를 임의로 만들지 말고 먼저 이 장부에 축을 등록한다.

## 4. COVERAGE RECORD FIELDS
각 세트 생성 후 아래 값을 갱신한다.

|필드|의미|
|---|---|
|CONCEPT_ID|고유 개념 ID|
|PRIORITY|R/S/C/X|
|SOURCE_SCOPE|교과서/학습지/범위 근거|
|TARGET_MIN|한 종합세트에서 권장 최소|
|TARGET_MAX|권장 최대|
|GENERATED_COUNT|현재 세트 실제 출제수|
|RECENT_3SET_COUNT|최근 3세트 누적|
|QUESTION_FORMS|최근 사용 유형|
|ASSET_TYPES|최근 사용 자료형|
|LAST_USED_SET|마지막 사용 SET_ID|
|COVERAGE_STATUS|UNMEASURED/UNDER/OK/OVER/BLOCKED|
|NOTES|주의사항|

## 5. INITIAL SCOPE REGISTRY

### 5-1. 공통국어2

|CONCEPT_ID|PRIORITY|SOURCE_SCOPE|핵심 평가축|STATUS|
|---|---:|---|---|---|
|KOR-TAN-CORE|R|미래엔 p10~99 + 학교 보충 「탄궁가」|화자 처지, 빈궁 인식, 대응 태도, 시상 전개|UNMEASURED|
|KOR-TAN-EXPR|R|동일|가사 형식, 반복·열거·대조, 자조·해학|UNMEASURED|
|KOR-PAL-OBS|R|학교 보충 「팔원」|관찰 사실과 화자 추론 분리|UNMEASURED|
|KOR-PAL-CONTEXT|S|동일|인물 처지, 공간 이동, 시대·사회 맥락, 시어 의미|UNMEASURED|
|KOR-MEM-TIME|R|학교 보충 「기억할 만한 지나침」|과거 사건과 현재 회상, 시간 구조|UNMEASURED|
|KOR-MEM-DISTANCE|S|동일|화자-대상 거리, 타인의 고통에 대한 기억|UNMEASURED|
|KOR-AUT-CORE|R|칸트→헤겔 자율성 비문학|도덕적 자율성/인륜적 자율성의 공통점·차이|UNMEASURED|
|KOR-IZONDANG|X|박지원 「이존당기」|비상/참고 비교 전용|BLOCKED|

권장 종합세트 구조:
- 직접 확인 10~15%
- 문맥·표현 15~20%
- <보기> 적용 20~25%
- 비교 15~20%
- HALF_TRUE 15~20%
- 복수조건 10~15%

### 5-2. 통합과학2

|CONCEPT_ID|PRIORITY|SOURCE_SCOPE|핵심 평가축|STATUS|
|---|---:|---|---|---|
|SCI-GT-FOSSIL|R|p14~19 지질 시대|표준화석·시상화석·화석 생성|UNMEASURED|
|SCI-GT-TIME|R|동일|연대표·시기·대멸종·회복구간|UNMEASURED|
|SCI-EV-SELECTION|R|p20~35 진화·생물다양성|변이·자연선택·내성|UNMEASURED|
|SCI-EV-DIVERSITY|R|동일|종/유전적 다양성, 단편화, 생태통로, 외래종|UNMEASURED|
|SCI-OR-ELECTRON|R|p38~45 산화·환원|산소/전자 이동, 산화·환원 판정|UNMEASURED|
|SCI-OR-REACTIVITY|R|동일|금속-금속이온, 반응성 서열, 미지 금속|UNMEASURED|
|SCI-OR-QUANT|R|동일|양이온/전체 이온 수, 입자모형, 질량 변화|UNMEASURED|
|SCI-OR-EXPERIMENT|S|동일|순차 투입, 그래프, 변인 통제, 가설 검증|UNMEASURED|
|SCI-EE-ENERGY|R|p82~91 지구 환경 변화|복사평형, 열수지, 알베도, 온실효과|UNMEASURED|
|SCI-EE-CIRCULATION|R|동일|대기대순환, 무역풍, 용승, 엘니뇨·라니냐|UNMEASURED|
|SCI-EM-INDUCTION|R|p102~109 전자기 유도·발전|자석·코일 이동, 방향·세기, 감은 수·속력|UNMEASURED|
|SCI-EM-GENERATION|S|동일|발전기, 에너지전환, 복수코일, 시간그래프|UNMEASURED|

20문항 과학 권장:
- MATERIAL_BASED ≥ 10
- TRUE_VISUAL_PLANNED ≥ 6
- TRUE_VISUAL_ESSENTIAL ≥ 4
- 가능한 경우 문항 구조 8종 이상

### 5-3. 통합사회2

|CONCEPT_ID|PRIORITY|SOURCE_SCOPE|핵심 평가축|STATUS|
|---|---:|---|---|---|
|SOC-A-JUSTICE-CONCEPT|R|A: 천재 p36~43 + A학습지 1호|불평등·평등·형평성·정의 구분, 정의의 필요성|UNMEASURED|
|SOC-A-ARISTOTLE|R|A: 학습지 1호|일반적·분배적·교정적·교환적 정의 구분과 사례 적용|UNMEASURED|
|SOC-A-PUNISHMENT|R|A: 학습지 1호|칸트 응보주의와 베카리아 공리주의의 명시 주장·정당한 함의|UNMEASURED|
|SOC-A-DISTRIBUTION|R|A: 학습지 2호|능력·업적·필요 기준의 특성·장점·한계와 사례 적용|UNMEASURED|
|SOC-A-THOUGHT_MAP|R|『생각의 지도』 p156~233 + canonical source registry|논리/경험·변증법·사회생태 기원·제도 적용·귀인·문화편향·프라이밍, 평균→개인 오류|UNMEASURED|
|SOC-C-RIGHTS|R|C: 천재 p8~23 + C학습지 비X 영역|인권·기본권·헌법 적용|UNMEASURED|
|SOC-C-REMEDY|R|동일|권리구제 기관·절차·효과|UNMEASURED|
|SOC-C-COLLISION|R|동일|권리충돌·조정, 기본권 제한|UNMEASURED|
|SOC-B-GLOBAL|R|B: p98~107 + B학습지|세계화·지역화, 세계도시, 다국적기업|UNMEASURED|
|SOC-B-POP|S|B: p124~133 + B학습지|인구분포, 피라미드, 변천, 이동|UNMEASURED|
|SOC-X-P44_49|X|천재 p44~49|현재 범위 제외|BLOCKED|
|SOC-X-P24_26|X|천재 p24~26|현재 범위 제외|BLOCKED|
|SOC-X-C_USER_MARK|X|C 학습지 손글씨 X 영역|정답근거/오답필수지식/<보기>/서답 채점요소 모두 금지|BLOCKED|

추가 규칙:
- A학습지 원문 식별자는 `quality/source/SOC_A_SCHOOL_WORKSHEETS_2026_V1.0.yaml`에서 Drive ID와 SHA-256으로 잠근다.
- A학습지의 빈 기입란은 제외 범위가 아니며, 근거 없는 내용을 보충하는 생성 슬롯도 아니다.
- `USER_X_EXCLUSION`이 모든 하위 범위보다 우선한다.
- 종합세트 인구 비중 기본 상한 20%.
- B 단독 세트는 B학습지 직접 근거 자료/문항 비중 최소 60%.



### 5-3-F. 통합사회2 — 2026-2 기말 (2026-12-01 갱신)
위 5-3 표는 중간고사 범위 기록이다. 기말 출제는 이 표만 쓴다.
근거: `ops/exams/DONGBUK_2026_2_FINAL_SCOPE_NOTICE.yaml`, `quality/source/SOC_FINAL_SCHOOL_WORKSHEETS_2026_V1.0.yaml`, `subjects/SOCIAL_MASTER_V4.2.md`

|CONCEPT_ID|PRIORITY|SOURCE_SCOPE|핵심 평가축|STATUS|
|---|---:|---|---|---|
|SOC-F-A-LIBCOM|R|A: 천재 p44~49 + 학습지 3호|자유주의 vs 공동체주의, 후손 책임·상속세 사례, 매킨타이어|UNMEASURED|
|SOC-F-A-RAWLS-NOZICK|R|동일|롤스(원초적 상태, 1원칙 우선, 차등·기회균등) vs 노직(취득·이전·교정, 최소 국가), 공통점|UNMEASURED|
|SOC-F-A-INEQUALITY|R|A: p51~57 + 학습지 4호|계층 양극화, 공간 불평등, 사회적 약자·소수자|UNMEASURED|
|SOC-F-A-WELFARE|R|동일|사회 보험·공공 부조·사회 서비스 비교, 적극적 우대 조치, 지역 격차 완화, 시민 실천(피터 싱어)|UNMEASURED|
|SOC-F-A-TEXTONLY|S|A: p50, p58~61, p108 교과서 본문|학습지 없는 쪽 — 교과서 본문 근거만|UNMEASURED|
|SOC-F-A-PEACE|R|A: p109~115 + 학습지 5·6호|갈퉁 세 폭력·적극적 평화, 국제 사회 행위 주체|UNMEASURED|
|SOC-F-A-DIVISION|R|A: p116~123 + 학습지 7호|남북 분단 배경·과정 순서, 동아시아 역사 갈등·해결 방안|UNMEASURED|
|SOC-F-B-ENERGY|R|B: p134~141 + 5-2 학습지 + 보충|화석 에너지 3종, 편재·이동, 신/재생 에너지, 입지 조건, 에너지 문제|UNMEASURED|
|SOC-F-B-CLIMATE|R|동일|기후변화 문제, 협약 3개, 탄소중립, 적응력·기후정의, RE100·ESG·배출권 거래제|UNMEASURED|
|SOC-F-B-SUSTAIN|R|동일|지속가능한 발전 의미·필요성·제도·개인 노력|UNMEASURED|
|SOC-F-B-FUTURE|S|B: p142~151 + 5-3 학습지 + 보충|미래 사회 협력·갈등, 과학기술 긍정·부정, 생태환경, 세계시민|UNMEASURED|
|SOC-F-C-CAPITALISM|R|C: p64~71 + C 학습지 1~4쪽|자본주의 4단계(스미스·케인스·하이에크), 경제 체제 비교, 헌법 제119조, 시장-정부 보완|UNMEASURED|
|SOC-F-C-CHOICE|R|C: p72~79 + C 학습지 7~8쪽 + 기회비용 보충|기회비용·매몰 비용·순편익 계산, 시장 실패(독과점·공공재·외부 효과), 지속가능발전·SDGs|UNMEASURED|
|SOC-F-C-ECON-AGENTS|R|C: p72~79 + C 학습지 9쪽|정부·기업·노동자·소비자의 역할과 책임|UNMEASURED|
|SOC-F-C-FINANCE|S|C: p80~83 + C 학습지 14~15쪽|금융 자산 종류, 수익성·유동성·안전성, 포트폴리오 — 83쪽 경계 HUMAN_CHECK|UNMEASURED|
|SOC-F-C-P25_26|S|C: 천재 p25~26|학습지 없음 — 교과서 본문 근거만|UNMEASURED|
|SOC-FX-MIDTERM|X|천재 p8~23, p36~43, p98~107, p124~133, 『생각의 지도』 p156~233|기말 범위 밖(OLD_SCOPE_LEAK)|BLOCKED|

추가 규칙:
- 중간고사 표의 `SOC-X-P44_49`, `SOC-X-P24_26` 제외는 기말에서 해제된다(p44~49, p25~26 포함). p24는 기말에도 범위 밖.
- 기말 허용 인물: 롤스, 노직, J.S. 밀, 매킨타이어, 갈퉁, 피터 싱어(아리스토텔레스는 배경으로만).
- 인구(p126~133)는 기말 범위 밖이므로 인구 비중 상한 규칙은 기말에 적용하지 않는다.
- 기말 학교 시험 배점은 A 7+1, B 7+1, C 8+0.

#### SOC-A-THOUGHT_MAP subaxes — 2026-09-24
Canonical source: `quality/source/SOC_A_THOUGHTMAP_P156_233_2026_V1.0.yaml`

- `SOC-A-TM-VALIDITY_PLAUSIBILITY`: 형식적 타당성 vs 경험적 그럴듯함
- `SOC-A-TM-DIALECTIC_CHANGE` / `CONTRADICTION` / `RELATIONSHIP`: 변증법 3원리
- `SOC-A-TM-CONTRADICTORY_EVIDENCE`: 상반 연구 결과의 처리
- `SOC-A-TM-CAUSAL_CHAIN`: 생태↔경제↔사회구조↔주의↔형이상학↔인식론↔사고
- `SOC-A-TM-FIELD_DEPENDENCE`: 장의존성/장독립성과 사회구조
- `SOC-A-TM-INSTITUTION_APPLICATION`: 의학·법·기업·과학·계약·인권·종교 사례
- `SOC-A-TM-ATTRIBUTION`: 기본적 귀인 오류와 상황 정보
- `SOC-A-TM-IQ_CULTURE_BIAS`: 문화 공정성·검사 방식에 따른 순위 변화
- `SOC-A-TM-MODERNIZATION`: 현대화와 서구화 구분
- `SOC-A-TM-BICULTURAL_PRIMING`: 이중문화·프라이밍과 사고의 가변성

HARD GUARDRAIL:
집단 평균→개인 일반화, 선천적 능력 차이, 문화 본질주의, 생태 단일결정론을 정답 근거로 사용하지 않는다.

#### 통합사회2 사용자 제공 문제집 구조참조 — 2026-09-24
참조 파일: `quality/source/SOC_USER_WORKBOOK_REFERENCE_20260924_V1.0.yaml`

이 참조는 SCOPE SOURCE가 아니라 QUESTION_FORM / DIFFICULTY / VISUAL-DATA reference다.
현재 CONCEPT_ID는 유지하고 아래 세부축을 내부 blueprint 태그로 사용한다.

- `SOC-B-GLOBAL`
  - GLOBAL_CORE
  - LOCALIZATION_GLOCALIZATION
  - MNC_FUNCTIONAL_SPATIAL_DIVISION
  - MNC_LOCATION_FACTOR
  - FAIR_TRADE_VALUE_CHAIN
- `SOC-B-POP`
  - POP_DISTRIBUTION_FACTOR
  - POP_PYRAMID_COMPARE
  - AGE_STRUCTURE_RATIO
  - DEMOGRAPHIC_TRANSITION
  - MIGRATION_PUSH_PULL
  - LOW_FERTILITY_AGING
  - POPULATION_POLICY_RESPONSE

사용자 선별 기준상 B 인구 직접 범위 구조참조는 48문항이다.
에너지·신재생에너지·지속가능발전 문제는 `SOC-B-POP` 커버리지에 계산하지 않는다.
C 문제집 문항은 반드시 학교 C source와 X-mark index를 거쳐야 하며, 문제집 단원 전체를 C 범위로 간주하지 않는다.
A 문제집 문항 중 자유지상주의/공동체주의·노직·적극적 우대조치·공간 불평등·사회보험 세부는 학교자료가 직접 끌어오지 않는 한 구조참고만 허용한다.

### 5-4. 한국사2

|CONCEPT_ID|PRIORITY|SOURCE_SCOPE|핵심 평가축|STATUS|
|---|---:|---|---|---|
|HIS-COL-CONTROL|R|미래엔 p10~63|일제 통치·정책·시기 식별|UNMEASURED|
|HIS-MOV-NATIONAL|R|동일|민족주의 계열 활동·단체·인물|UNMEASURED|
|HIS-MOV-SOCIAL|R|동일|사회주의 계열 활동·단체·인물|UNMEASURED|
|HIS-MOV-UNITY|R|동일|민족협동전선·연대·변화|UNMEASURED|
|HIS-RES-ARMED|R|동일|무장투쟁·지역·단체·전후관계|UNMEASURED|
|HIS-CULT-EDU|S|동일|교육·문화·언론·실력양성 관련 활동|UNMEASURED|
|HIS-LIBERATION|R|동일|광복, 건국 준비, 조직·강령·인물|UNMEASURED|
|HIS-SOURCE-ID|R|전 범위|법령·신문·사료·강령 식별|UNMEASURED|
|HIS-TIMELINE|R|전 범위|사건 선후관계·연표|UNMEASURED|

20문항 이상 권장:
- 사료/지도/연표/신문/사진/조직도 기반 ≥ 7문항

### 5-5. 인공지능기초

|CONCEPT_ID|PRIORITY|SOURCE_SCOPE|핵심 평가축|STATUS|
|---|---:|---|---|---|
|AI-CORE-CONCEPT|R|길벗 p10~53, p56~99|AI 기본 개념·사례 적용|UNMEASURED|
|AI-SEARCH-DFS|R|현재 학교 범위 내|DFS 탐색 순서·방문 규칙|UNMEASURED|
|AI-SEARCH-BFS|R|동일|BFS 탐색 순서·방문 규칙|UNMEASURED|
|AI-KR-REASON|S|동일|지식표현·추론|UNMEASURED|
|AI-ML-PROCESS|R|동일|기계학습 절차|UNMEASURED|
|AI-DATA-PREP|R|동일|수집·전처리·EDA|UNMEASURED|
|AI-DATA-VIZ|R|동일|그래프·상관계수표 해석|UNMEASURED|
|AI-CODE-INTERP|S|동일|코드 결과 해석|UNMEASURED|

20문항 기준:
- 범위상 가능하면 실제 자료해석형 ≥ 6문항

## 6. PRE-GENERATION RULE
새 세트를 만들기 전:
1. PRODUCT_MODE와 TARGET_RANGE를 확인한다.
2. X/BLOCKED 항목을 제거한다.
3. R 항목 중 `UNDER` 또는 `UNMEASURED`를 우선한다.
4. 최근 3세트에서 과다사용된 CONCEPT_ID/QUESTION_FORM에는 재사용 패널티를 준다.
5. 문항 청사진에 CONCEPT_ID를 반드시 부여한다.

## 7. POST-GENERATION UPDATE
세트 생성 후:
- GENERATED_COUNT 기록
- RECENT_3SET_COUNT 갱신
- QUESTION_FORMS 기록
- ASSET_TYPES 기록
- LAST_USED_SET 기록
- 오류가 있었으면 ERROR_ID 연결
- QA BENCH 대상 세트면 BENCH_ID 연결

## 8. COVERAGE JUDGEMENT
기본 판정:
- GENERATED_COUNT = 0 → UNDER
- TARGET_MIN 미만 → UNDER
- TARGET_MIN~TARGET_MAX → OK
- TARGET_MAX 초과 또는 최근 3세트 반복 과다 → OVER
- X 범위 → BLOCKED

종합세트의 목표는 모든 R 항목을 무조건 1문항씩 넣는 것이 아니라,
시험 비중·학교자료 강조·학교 기출 DNA에 따라 가중 배분하되 핵심 범위의 장기 공백을 만들지 않는 것이다.

## 9. SET LOG TEMPLATE
```yaml
SET_ID:
DATE:
SUBJECT:
PRODUCT_MODE:
TARGET_RANGE:
ITEM_COUNT:
CONCEPT_COVERAGE:
  - CONCEPT_ID:
    COUNT:
    QUESTION_FORMS:
    ASSET_TYPES:
ERROR_IDS: []
QA_BENCH_ID:
NOTES:
```

## 10. RELEASE RULE
이 Ledger의 범위 정보가 ACTIVE MASTER와 충돌하면 즉시 동기화한다.
단, 사용자·교사의 최신 명시적 범위 정보가 있으면 Ledger와 MASTER 모두 그 정보에 맞춰 수정한다.
