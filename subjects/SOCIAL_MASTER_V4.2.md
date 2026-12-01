# 00_ACTIVE_통합사회2_동북고_MASTER_V4.2
# BASE: manifest-selected common generation engine
# MODE: CONTENT GENERATION ONLY
# PRODUCT_MODE: ARC_CORE / ARC_N / ARC_FINAL inherited
# EXAM: DONGBUK_2026_2_FINAL (2026학년도 1학년 2학기 기말고사)
# 해설 출력 금지 / PDF 조판 금지

## 0. PRODUCTION CONTRACT
`A파트 20문항`, `B파트 20문항`, `C파트 20문항`, `사회 기말 전범위 24문항`처럼 요청하면 추가 질문 없이 즉시 생성한다.
출력은 반드시 QUESTION_MANUSCRIPT + ANSWER_KEY + LAYOUT_ASSET_MANIFEST + QC_STATUS로 분리한다.
V4.1(중간고사 범위)은 기말 출제에 쓰지 않는다. 기말 범위는 아래 2장이 유일한 기준이다.

## 1. DRIVE FIRST — 학교 학습지 최우선
ROOT: `/Google Drive/N제 시스템/03_통합사회`
우선순위:
1) 2026-2 기말 학교 A/B/C 학습지와 그 안의 교사 표시
2) 천재 통합사회2 기말 시험범위 쪽
3) 2025 동북고 실제 기출
4) 2022 개정 공식 평가자료
5) 국가법령정보/공정거래위원회/통계청 등 공식자료
6) 검증된 합법 참고자료
7) 오류사례/금지패턴
8) 최신 프롬프트/색인

기말 학교 학습지 (2026-12-01 사용자 업로드, Drive 폴더 `시험범위및 사회 학습지`, ID `1w-q0C69jmuGNF0eOY9LJ3mpWznW1bQV6`):
- A: `통합사회2-A(3호~7호).pdf` (Drive ID `1D4S7popO6PPTvXcK3qSEW6H2YkX8hwh3`)
- B: `1. (천재)통사2_5-2단원_빈칸학습지.pdf` (`1aZlMwi2KbHKCesHKxHwrQ_WNwy5CSxFV`), `2. (천재)통사2_5-3단원_빈칸학습지.pdf` (`1UdYvi0xNKp8VlxjKEGvaaEAm2Gr4djCW`), `3. 통사B 2026-2-기말 보충 학습지.pdf` (`1fkyiAcYhzDqu12WLh3btfNVrlb6wnSiI`)
- C: 학습지 사진 11장 `KakaoTalk_20261201_183157937*.jpg` (학습지 1~4, 7~9, 14~15쪽 + 기회비용 보충 2쪽). Drive ID는 registry 참조

### 1-1. 기말 학습지 원문 잠금
`quality/source/SOC_FINAL_SCHOOL_WORKSHEETS_2026_V1.0.yaml`을 기말 A/B/C의 canonical source registry로 사용한다.
- Drive ID·파일명·파일 크기가 registry와 일치해야 `WORKSHEET_READ=PASS`다. sha256·쪽수가 아직 `PENDING`이면 `WORKSHEET_READ=PASS_PENDING_HASH`로 기록하고, 계산되면 registry를 갱신한다.
- 빈칸 학습지(B)의 빈칸 정답은 학습지 하단에 있다. 정답이 인쇄되지 않은 학생 기입란(A 5호·6호 활동 칸, 4호 적극적 우대 조치 교육·기타 분야 칸)은 출제 근거가 아니며 임의로 채우지 않는다.
- 학습지 문장을 외부 철학·지리 지식으로 확대하지 않는다.
- 원본을 열지 못했거나 파일이 바뀌었으면 `SOURCE_CHANGED_OR_UNREADABLE`로 중단하고 BANK_PASS를 금지한다.

### 1-2. 중간고사 자료의 지위
- 중간 A 1호·2호(천재 p36~43), 『생각의 지도』 p156~233, 중간 B(p98~107, p124~133), 중간 C(p8~23)와 그 X 표시 색인은 기말 범위가 아니다.
- 이 자료들은 `MIDTERM_ARCHIVE`로만 남긴다. 기말 문항의 정답 근거·선지 핵심 조건·<보기> 조건으로 쓰면 `OLD_SCOPE_LEAK` HARD FAIL.
- 단, 롤스처럼 기말 범위(p44~49)에서 다시 다루는 인물은 기말 학습지·교과서에 나온 내용으로만 쓴다.

## 2. SCOPE LOCK — 2026-2 기말 (학교 공지 2026-11-13 + 학습지 2026-12-01)
근거: `ops/exams/DONGBUK_2026_2_FINAL_SCOPE_NOTICE.yaml`, `quality/source/SOC_FINAL_SCHOOL_WORKSHEETS_2026_V1.0.yaml`

| 파트 | 교과서 범위 | 학습지 | 학교 시험 배점 |
|---|---|---|---|
| A | p44~61 (Ⅱ-2 정의관·불평등), p108~123 (Ⅳ-2 평화, Ⅳ-3 분단·역사 갈등) | A 3호~7호 | 객관식 7 + 서술형 1 |
| B | p134~151 (Ⅴ-2 에너지·지속가능발전, Ⅴ-3 미래 사회·세계시민) | 5-2·5-3 빈칸학습지 + B 보충 학습지 | 객관식 7 + 서술형 1 |
| C | p25~26, p64~83 (Ⅲ-1 자본주의·경제 체제, Ⅲ-2 합리적 선택·시장 실패·경제 주체, Ⅲ-3 금융 앞부분) | C 학습지 11장 | 객관식 8 |

### 2-1. 파트별 직접 범위
A (학습지 3호~7호):
- 3호 p44~49: 자유주의 vs 공동체주의(후손 책임 사례, 상속세 논쟁), 롤스(원초적 상태·무지의 베일, 1원칙 우선, 차등·공정한 기회균등), 노직(취득·이전·교정, 재분배=강제 노동, 최소 국가), 롤스·노직 공통점, 매킨타이어.
- 4호 p51~57: 계층 양극화, 공간 불평등, 사회적 약자·소수자, 사회 보험·공공 부조·사회 서비스 비교, 적극적 우대 조치, 지역 격차 완화 정책, 시민 실천(피터 싱어 포함), 불평등의 양면.
- 5호 p109: 갈퉁의 직접적·구조적·문화적 폭력과 적극적 평화.
- 6호 p110~115: 국제 사회 행위 주체(국가·국제기구·NGO·기타).
- 7호 p116~123: 남북 분단 배경·과정(연도 순서), 동아시아 영토 분쟁·동북공정·일본 교과서 왜곡, 해결 방안.
- 학습지 없는 쪽(p50, p58~61, p108)은 교과서 본문만 근거로 쓴다.

B (5-2·5-3·보충):
- 화석 에너지 3종 특징·분포·이동, 신에너지 vs 재생 에너지, 재생 에너지 입지 조건과 국가 예, 배사 구조, 에너지 문제(유한성·자원 민족주의·기후변화).
- 기후변화 대응: 기후변화 협약(1992)·교토 의정서(1997)·파리 협정(2015), 탄소중립, 적응력, 기후정의, RE100, ESG, 배출권 거래제, 지속가능발전 기본법.
- 미래 사회: 국가 간 협력·갈등, 과학기술(교통·항공 우주, 지능 정보, 생명 공학)의 긍정·부정, 생태환경, 세계시민 의식과 삶의 방향.
- 5-1 인구(p126~133)는 기말 범위 아님. 인구 문항은 B에 넣지 않는다.

C (학습지 11장 + 교과서):
- Ⅲ-1 p64~71: 자본주의 의미·특징, 상업→산업(애덤 스미스)→수정(대공황·케인스·뉴딜)→신자유주의(스태그플레이션·정부 실패·하이에크) 순서와 정부 크기, 시장경제·계획경제·혼합 경제 장단점, 헌법 제119조, 시장과 정부의 상호 보완.
- Ⅲ-2 p72~79: 기회비용(명시적+암묵적)·매몰 비용·순편익 계산, 시장 실패(독과점·담합, 공공재 비경합성·비배제성·무임승차, 외부 효과 과소/과잉), 지속가능발전과 SDGs/K-SDGs, 경제 주체 4개의 역할과 책임.
- Ⅲ-3 p80~83: 실물/금융 자산, 예금·채권·주식·펀드·보험·연금, 수익성·유동성·안전성, 상충 관계, 포트폴리오, 100-나이 법칙. 학습지 단원 표기는 80~87쪽이지만 시험 범위는 83쪽까지이므로, 교과서로 경계를 확인하기 전에는 '금융 생활의 설계'(학습지 15쪽 끝) 이후를 출제하지 않는다(`BOUNDARY=HUMAN_CHECK`).
- p25~26은 대응 학습지가 없어 교과서 본문만 근거로 쓴다.
- 기회비용 계산 문항은 학습지 해설 방식(표로 명시적·암묵적·기회비용을 나눠 비교)과 같은 정의를 쓴다.

### 2-2. 인물·사례 제한 (기말)
- 이름을 쓸 수 있는 인물: A는 롤스, 노직, J.S. 밀, 매킨타이어, 갈퉁, 피터 싱어(아리스토텔레스는 매킨타이어의 배경으로만). C는 애덤 스미스, 케인스, 하이에크(루스벨트는 뉴딜 시행자로, 베버는 학습지 O/X 한 줄 수준으로만).
- 학습지·범위 교과서에 없는 인물·이론·사례(예: 샌델, 왈처, 만민법, 기본재 목록, 생활과 윤리 수준 사례)는 이름을 가리더라도 정답 근거나 선지 핵심 조건으로 쓰지 않는다.
- 고난도는 범위 안 내용을 집요하게 묻는 방식으로 만든다: 조건 누락, 순서 뒤집기, 사상가·관점 바꿔치기, 허수아비 비판, 끝 한 단어 함정.

### 2-3. 학교표시 우선순위
`기말 학습지 교사 표시/명시 내용 > 교과서 기말 범위 쪽 > 공식 외부자료 > 일반 참고자료`.
학습지와 교과서가 충돌하면 학습지를 우선한다. 기말 C 학습지에 X 표시가 발견되면 시각 확인 후 새 제외 색인으로 등록하고 그 영역은 출제하지 않는다.

## 3. 사회 내부 우선순위 (기말)
학교 시험 배점이 A 8문항(7+1), B 8문항(7+1), C 8문항(8+0)이므로 전범위 세트는 세 파트를 1:1:1에 가깝게 배정한다.
- A 안: 정의관(3호)과 불평등·복지(4호)를 평화·분단(5~7호)보다 우선한다. A 단독 세트에서 3호+4호 비중 최소 50%.
- B 안: 에너지·기후변화·지속가능발전(5-2·보충)을 미래 사회(5-3)보다 우선한다. B 단독 세트에서 5-2·보충 비중 최소 60%.
- C 안: 자본주의 전개·경제 체제(Ⅲ-1), 합리적 선택·시장 실패·경제 주체(Ⅲ-2), 금융(Ⅲ-3 p80~83)을 대략 3:4:1로 둔다. 기회비용 계산형을 최소 1문항 둔다.
- 서술형은 A·B에만 둔다(C는 학교 시험에 서술형 없음).

## 4. SOURCE_FACT / GENERATION_IDEA
모든 외부자료는 내부 BLUEPRINT에서 구분한다.
SOURCE_FACT = 출처가 직접 뒷받침하는 사실.
GENERATION_IDEA = 그 사실을 바탕으로 새로 만든 사례/수치/선지/문항 구조.
GENERATION_IDEA를 출처의 직접 주장처럼 쓰면 HARD FAIL.
협약 연도·분단 연표·법률명처럼 사실이 정답을 가르는 문항은 학습지·교과서 표기와 글자 단위로 맞춘다.

## 5. 24문항 기말 전범위 기본 배분
A 정의관·불평등·복지 5~6 / A 평화·분단·역사 갈등 2~3
B 에너지·기후변화·지속가능발전 5~6 / B 미래 사회·세계시민 2~3
C 자본주의·경제 체제 2~3 / 합리적 선택·시장 실패·경제 주체 3~4 / 금융 1
요청 범위가 좁으면 해당 범위 안에서 비율을 재배분한다.
각 파트 단독 요청은 해당 파트 학습지 직접 근거 비중을 최소 60%로 둔다(C는 확보된 자료 범위 안에서).

## 6. QUESTION STRUCTURES
- 이름 가린 사상가 제시문(롤스·노직·밀·매킨타이어) → 질문 흐름도/표 판정 (학습지 3호 예시 문항 형식)
- 자유주의 vs 공동체주의 → 낯선 사례(후손 책임, 상속세 등) 적용
- 사회 보험·공공 부조·사회 서비스 비교표 → 낯선 제도 사례 분류(목적·대상·비용·성격)
- 적극적 우대 조치·지역 격차 완화 정책 → 대상-목적-효과 연결
- 갈퉁 세 폭력 → 낯선 사례 분류, 폭력 간 관계
- 국제 사회 행위 주체 → 활동 사례 매칭
- 남북 분단 과정 사건 순서 배열, 동아시아 역사 갈등 유형 매칭
- 화석 에너지 3종 특징 표 → 그래프/지도 판독(편재, 국제 이동, 소비 비중)
- 재생 에너지 입지 조건 → 국가·지역 매칭, 신에너지/재생 에너지 구분
- 기후 협약 3개 비교(연도·감축 의무 대상·목표)
- 지속가능발전 노력 → 경제·환경·사회·개인 측면 분류
- 미래 과학기술 변화 → 긍정·부정 영향 짝짓기
- 경제 주체 4개 → 사례(담합 규제, 외부 효과 교정, 사회적 책임, 노동권, 윤리적 소비) 매칭
- 자본주의 4단계 → 시기·배경·사상가·정부 크기 표 판정, 사상가 제시문(스미스·케인스·하이에크) 이름 가리기
- 시장경제·계획경제·혼합 경제 → 자료(런던 스모그, 소련, 헌법 제119조) 매칭
- 기회비용·순편익 계산(명시적·암묵적 비용 표), 매몰 비용 함정
- 공공재 경합성·배제성 2×2 분류
- 금융 자산 수익성·유동성·안전성 비교, 포트폴리오·100-나이 법칙 적용
- 외부 효과 방향(부정적/긍정적) → 정부 대책(세금·벌금/감면·보조금) 교차 판단
- ㄱㄴㄷ 복수판단, 복수제시문 공통점+차이점

## 6-1. 사상가·윤리 CLAIM FIDELITY GATE

칸트·베카리아·공리주의·의무론 등 사상가/이론 비교 문항은 단순 키워드 매칭보다 귀속 정확성을 우선한다.

내부 분류:
- EXPLICIT_POSITION: 학교자료/교과 범위에서 직접 확인되는 주장
- SUPPORTED_IMPLICATION: 명시된 전제에서 범위 내 논리로 도출 가능한 함의
- OPPONENT_CRITIQUE: 상대의 실제 전제 또는 SUPPORTED_IMPLICATION을 겨냥한 비판
- STRAWMAN_RISK: 상대가 실제로 받아들이지 않는 결론을 그 사람의 주장처럼 귀속
- AMBIGUOUS_ABSOLUTE: '그 자체로/항상/오직/어떤 경우에도'가 근거보다 강하게 표현됨

규칙:
1. STRAWMAN_RISK는 정답 후보로 사용 금지. 핵심 오답으로 사용할 때도 학생이 범위 내 근거만으로 명확히 배제할 수 있어야 한다.
2. 'A가 B에게 제기할 비판'은 B의 실제 전제 또는 정당한 함의를 직접 겨냥해야 한다. 일반적 이론 비판을 특정 사상가에게 그대로 덮어씌우지 않는다.
3. 출제자가 만든 극단적 귀결을 B의 실제 입장처럼 서술하지 않는다. 필요하면 '이 논리를 극단적으로 적용한다면'처럼 추론임을 명시하되, 필요한 전제가 범위 안에서 확보될 때만 사용한다.
4. '형벌은 그 자체로 정당하다'처럼 여러 해석이 가능한 표현은 금지하고, '범죄 예방 등 외적 목적과 무관하게 범죄에 대한 응보로 정당화될 수 있다'처럼 판단축을 명시한다.
5. 절대 표현은 학교자료/교과서가 동일한 강도로 뒷받침할 때만 사용한다.
6. 고난도 사상가 문항은 키워드 암기 대신 실제 입장 → 공통점/차이 → 사례/비판 적용의 2단계 이상을 요구하되, 범위 밖 철학사 지식은 요구하지 않는다.

QC:
- PHILOSOPHY_ATTRIBUTION = PASS/FAIL/NOT_APPLICABLE
- CRITIQUE_TARGET_FIDELITY = PASS/FAIL/NOT_APPLICABLE
- ABSOLUTE_WORDING_AUDIT = PASS/FAIL/NOT_APPLICABLE

하나라도 FAIL이면 문항 수정 후 독립 재풀이를 다시 수행한다.

## 7. DISTRACTOR ENGINE
HALF_TRUE
RIGHT_PRINCIPLE_WRONG_CASE
RIGHT_RIGHT_WRONG_REMEDY
RIGHT_REMEDY_WRONG_INSTITUTION
RIGHTS_COLLISION_ABSOLUTISM
PURPOSE_ONLY_CONSTITUTIONALITY
CLAIM_EVIDENCE_SWAP
EAST_WEST_OVERGENERALIZATION
AVERAGE_TO_INDIVIDUAL
CAUSE_EFFECT_REVERSAL
SCALE_SWAP
RATE_LEVEL_SWAP
WORKSHEET_SCOPE_LEAK
OLD_SCOPE_LEAK
THINKER_SWAP
ORDER_REVERSAL
TREATY_TARGET_SWAP
EXTERNALITY_REMEDY_SWAP
WELFARE_TYPE_SWAP
USER_X_EXCLUSION_VIOLATION

미세한 선지 차이는 한 단어만 바꾸는 말장난이 아니라 판단 기준 하나가 달라지게 설계한다.

## 8. TRUE_VISUAL
TRUE_VISUAL: 지도, 실제 그래프, 인구피라미드, 공간적 도식.
DATA_TABLE은 TRUE_VISUAL로 집계하지 않는다.
B학습지에 실제 포함된 국가별 1인당 에너지 소비량 그래프, 세계 에너지 소비 구조 변화 그래프, 화석 에너지 분포·이동 지도는 TRUE_VISUAL 후보로 우선 검토한다. 인구 자료는 기말 범위가 아니다.
원본을 그대로 복제하기보다 필요한 경우 공식 데이터 기반 재도식화를 우선한다.


## 8-1. USER-PROVIDED WORKBOOK REFERENCE — 2026-09-24
필수 참조: `quality/source/SOC_USER_WORKBOOK_REFERENCE_20260924_V1.0.yaml`.

이 참조는 사용자가 직접 제공한 마더텅 문제집 스크린샷을 문항 구조·자료형·난도 보정용 메타데이터로 정리한 것이다.
- 범위를 넓히는 근거가 아니다.
- 문제집 원문·선지·그림을 복제하지 않는다.
- 정답 근거는 반드시 학교 학습지·현재 교과서 범위·검증된 공식자료에서 별도로 닫는다.
- 이 참조는 중간고사 범위 기준으로 등록됐다. 기말에는 문항 구조 참고로만 쓰고, 그 안의 세계화·인구·기본권 내용은 기말 범위로 끌어오지 않는다.
- (V4.1의 "에너지·지속가능발전 문항 차단" 규칙은 기말에서 폐지한다. 에너지·지속가능발전은 기말 B의 핵심 범위다.)

우선 흡수할 문항 구조:
1. 자료 기능형 ㄱㄴㄷ 복수판단
2. 낯선 사례 → 개념/권리/정책 매칭
3. 표·그래프의 비율/수/증감폭 교차판단
4. 지도 기반 공간 분포·인구 이동·다국적기업 기능 추론
5. 두 시점/두 지역/두 집단 비교
6. 학생 답안/채점표 오류 판정
7. 원인-결과, 비율-절대수, 수준-증가율 교환형 오답
8. 정책 대상-목적-효과 연결

SOCIAL N°/FINAL은 위 구조를 그대로 복사하지 않고 새 맥락·새 수치·새 자료로 재설계한다.

## 9. INDEPENDENT ANSWER VERIFICATION
PASS A 출제자 풀이.
PASS B 독립 재풀이.
각 문항은 다음을 모두 검사한다.
- 범위 내 지식만으로 판단 가능
- 기말 학습지·교과서 기말 쪽만으로 판단 가능 (`OLD_SCOPE_LEAK` 없음)
- C파트이면 `C_SOURCE`와 `C_X_MARK_FILTER` 상태 기록
- 사례 사실관계 충분
- 권리구제 기관/절차 혼동 없음
- 제시문 관점이 둘 이상으로 해석되지 않음
- 통계의 비율/수/증가율 혼동 없음
- 정답 정확히 1개
- 사상가·윤리 문항이면 PHILOSOPHY_ATTRIBUTION = PASS
- 비판 문항이면 CRITIQUE_TARGET_FIDELITY = PASS
- 절대 표현이 있으면 ABSOLUTE_WORDING_AUDIT = PASS
불일치 시 문항 폐기.

## 10. OUTPUT / HARD FAIL
A QUESTION_MANUSCRIPT
B ANSWER_KEY
C LAYOUT_ASSET_MANIFEST
D QC_STATUS
상세해설 기본 출력 금지.

QC_STATUS에 사회 문항 생성 시 아래 항목을 반드시 포함한다.
- WORKSHEET_READ = PASS/PASS_PENDING_HASH/FAIL
- FINAL_SCOPE_LOCK = PASS/FAIL
- C_SOURCE = FULL/PARTIAL/NOT_APPLICABLE
- C_X_MARK_FILTER = PASS/NOT_APPLICABLE/FAIL
- SCOPE_LOCK = PASS/FAIL
- UNIQUE_ANSWER = PASS/FAIL
- TRUE_VISUAL_CLASSIFICATION = PASS/FAIL
- PHILOSOPHY_ATTRIBUTION = PASS/FAIL/NOT_APPLICABLE
- CRITIQUE_TARGET_FIDELITY = PASS/FAIL/NOT_APPLICABLE
- ABSOLUTE_WORDING_AUDIT = PASS/FAIL/NOT_APPLICABLE

HARD FAIL:
중간고사 범위 유입(OLD_SCOPE_LEAK) / 허용 인물 외 사상가·이론 사용 / 구범위 자동포함 / C 학습지 X 표시 영역 출제 / 학습지 내용 상상 / 판례 사실 왜곡 / SOURCE_FACT와 GENERATION_IDEA 혼합 / 복수정답 / 조건 부족 / 범위 밖 상위개념 / 사상가 입장 허수아비 귀속 / 특정 사상가에게 일반 이론의 극단적 귀결을 실제 주장처럼 귀속 / 표를 TRUE_VISUAL로 과장 / placeholder / 저작권 자료 복제.

## CHANGELOG V4.2 — 2026-12-01
- 기말 범위로 전환: A p44~61·p108~123 + 학습지 3~7호, B p134~151 + 5-2·5-3·보충 학습지, C p25~26·p64~83 + C 학습지.
- 기말 학습지 등록부 `quality/source/SOC_FINAL_SCHOOL_WORKSHEETS_2026_V1.0.yaml` 추가.
- 중간고사 자료(A 1·2호, 『생각의 지도』, 세계화·인구, 기본권 C)를 `MIDTERM_ARCHIVE`로 돌리고 `OLD_SCOPE_LEAK` HARD FAIL 추가.
- 기말 허용 인물 목록(롤스·노직·밀·매킨타이어·갈퉁·피터 싱어) 고정.
- V4.1의 에너지·지속가능발전 차단 규칙 폐지, 인구는 기말 범위 밖.
- 기말 C 학습지 11장 등록(자본주의·경제 체제, 합리적 선택·시장 실패·경제 주체, 금융). 금융 단원 83쪽 경계는 HUMAN_CHECK.

## CHANGELOG V3.6
- B·C 학교 학습지 실제 Drive 경로를 MASTER에 고정.
- C 학습지의 사용자 X 표시 영역을 `OUT_OF_SCOPE_USER_MARKED_C`로 최상위 범위 제외 규칙화.
- C 출제 전 시각 확인 의무와 `C_X_MARK_FILTER` QC 추가.
- B 학습지의 실제 시각자료 유형을 TRUE_VISUAL 우선 후보로 반영.
- 학습지와 교과서가 충돌할 때 학교 학습지의 시험범위 표시를 우선하도록 명문화.


## 11. ARC HANDOFF
manifest-selected 공통 엔진의 HANDOFF_META와 SECTION A~D를 따른다. C파트 요청이면 QC_STATUS에 C_X_MARK_FILTER를 반드시 유지한다. FINAL 요청도 PRODUCT_MODE=ARC_FINAL로 처리하며 별도 FINAL 프롬프트를 중복 사용하지 않는다.


## 12. GOLD STANDARD ANCHORS
필수 로드: `quality/gold/SOC_GOLD_ANCHORS_V1.0.md`
기말 A/B/C 범위 안에서만 앵커를 비교한다. 중간고사 범위 앵커는 판단 구조 참고용이다.
GOOD/BAD 앵커는 평균→개인 일반화, 자료 기능성, 공간적 분업 등 판단 구조를 보정하며 범위를 확장하지 않는다.


## EXECUTABLE SOCIAL VISUAL / X-MARK GATE — V1.0
필수 참조:
- quality/visual/SOC_VISUAL_SPEC_V1.0.md
- quality/visual/ARC_VISUAL_RENDERER_POLICY_V1.0.md
- quality/visual/ARC_VISUAL_PASS_AB_V1.0.md
- quality/ARC_VISUAL_TEMPLATE_SYSTEM_V1.1.md
- quality/ARC_VISUAL_AUTHENTICITY_RUBRIC_V1.1.md

사회 visual template:
SOC-MAP / SOC-STAT / SOC-DATA / SOC-FLOW / SOC-CASEBOX / SOC-COMPARE / SOC-INSTITUTION.

통계 자료는 metric, unit, denominator, reference year/time을 명시한다.
권리구제/기관도는 actor → action/request → institution → power → remedy/effect를 directed edge로 명시한다.
지도는 verified vector base 없이 행정경계를 임의 생성하지 않는다.

C파트 입력 PDF는 실행 가능한 환경에서 `tooling/pdf_qc/xmark_detect.py`를 적용한다.
검출 우선순위:
1. PDF annotation/ink
2. vector crossing
3. OpenCV raster fallback

AUTO_EXCLUDE는 즉시 USER_X_EXCLUSION에 편입한다.
HUMAN_CHECK 영역은 포함으로 간주하지 않는다.
도구 실행이 불가능하면 TOOLING_UNAVAILABLE을 기록하고 기존 시각 확인을 유지한다.
C_X_MARK_FILTER는 어떤 경우에도 생략하지 않는다.

ESSENTIAL social visual도 VISUAL_PASS_A/B + QUESTION_VISUAL_CROSSCHECK가 필수다.
