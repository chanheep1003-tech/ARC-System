# ARC N° 공통국어2 기말 문학 보충 4작품 80문항 — 품질 검수 보고서
- batch: `KOR-N-FINAL-LIT4-20261128` · ARC N° V2 · 선택형 80문항(서술형 없음)
- ruleset commit (작업 시작 시 고정): `01101c832a0f74f7253c2a4daacfc9a722687bb0` · 작업 브랜치 `claude/lucid-pascal-qn1xpn`
- 상태: **검토용 초안 (DRAFT_PREVIEW_NOT_RELEASABLE)** — 사용자 검토 전, Google Drive 미저장
## 1. 결과 요약
| 항목 | 결과 |
|---|---|
| 정답 일치 (독립 재풀이 5회) | 매 회 80/80 |
| 최종 난이도 (5차 판정) | 하(D2) 38 · 중(D3) 42 · 상(D4) 0 |
| 정답 위치 | {1: 16, 2: 16, 3: 16, 4: 16, 5: 16} · 같은 번호 3연속 없음 |
| 시험 범위 검사 | PASS (기말 확정 범위에 4작품 등록, 프로필 해시 결합) |
| 조판 / PDF 점검 | PASS · 24쪽 · 글자 깨짐 0 · 정답표 80문항 = 문항 데이터 일치 |
| 현실성 게이트 | PASS |

### 정식 출판을 막는 항목 (해결 안 됨, 사용자 결정으로 마감)
- **상 난도 부족 (BALANCE_D45, SET_TOO_EASY):** ARC N°는 D4+D5 15~35%를 요구하나 5차 판정 D4=0. 사용자 지시(2026-11-28 "하 이대로 마무리해")로 마감.
- **출처 구성 70/30 미충족 (GENERATION_SOURCE_MIX):** 80문항 모두 학교 프린트 원문 기반 창작(AI_ORIGINAL). 2026.10 고1 학평 [34~45]의 평가 축은 Drive 마스터 DB 요약으로만 참고했고, EBSi 원본 PDF는 이 세션에서 열지 않았으므로 기출 변형으로 기록하지 않음(출처를 꾸며 맞추지 않음).
- **38·60·79번 (OBVIOUS_KEY 판정):** 다른 문항의 선지가 정답 내용을 미리 보여 줌. 수정하지 않고 표시만 함.

## 2. 독립 재풀이 이력
| 회차 | 하 | 중 | 상 | 정답 일치 | 주요 조치 |
|---|---|---|---|---|---|
| 1차 | 70 | 10 | 0 | 80/80 | 초안 |
| 2차 | 69 | 11 | 0 | 80/80 | 약 40문항 오답 재작성 |
| 3차 | 47 | 31 | 2 | 80/80 | 22문항 형식 재설계(복수 판단·근거 짝짓기) |
| 4차 | 49 | 30 | 1 | 80/80 | 짝짓기 다수결 단서 제거, 상용 8문항 |
| 5차 | 38 | 42 | 0 | 80/80 | 두 조건 선지(AB/AD/CB/CD), 문항 간 노출 수정 |

- 검수자: 매 회 새 컨텍스트의 에이전트 2명(1~40, 41~80), 학생용 원고만 제공. **작성자와 같은 모델 계열이며 다른 모델·실제 학생 검수가 아님.** 정답률 자료 없음 → 난이도는 예상 난도.
- 5차 이후 사후 수정: 선지 마침표(10·19·25·38·47·49·60·66·67·68·79), 65번 ㄱ 문장(참·거짓 불변). 정답·선지 순서 변경 없음. 재검수 없음(정책상 사후 수정으로 기록).

## 3. 문항 배정표
| 번호 | 작품 | 평가 요소 | 형식 | 정답 | 차선 | 난이도(1→5차) | 구분 |
|---|---|---|---|---|---|---|---|
| 01 | 원유가 | STRUCTURE_OR_DEVELOPMENT | 내용 이해 | ④ | ③ | D2→D2→D2→D2→D2 | 핵심 |
| 02 | 원유가 | EXPRESSION_METHOD_AND_EFFECT | 부정형 판단 | ① | ③ | D2→D2→D2→D2→D2 | 핵심 |
| 03 | 원유가 | KEY_WORD_IMAGE_OBJECT_FUNCTION | 시어·소재 기능 | ④ | ① | D2→D2→D2→D2→D2 | 핵심 |
| 04 | 원유가 | KEY_WORD_IMAGE_OBJECT_FUNCTION | ㄱㄴㄷㄹ 복수 판단 | ④ | ⑤ | D2→D2→D3→D3→D3 | 핵심 |
| 05 | 원유가 | STRUCTURE_OR_DEVELOPMENT | ㄱㄴㄷㄹ 복수 판단 | ③ | ⑤ | D2→D2→D2→D2→D3 | 핵심 |
| 06 | 원유가 | KEY_WORD_IMAGE_OBJECT_FUNCTION | 비교·짝짓기 | ② | ③ | D3→D3→D3→D3→D3 | 핵심 |
| 07 | 원유가 | SPEAKER_ATTITUDE_OR_EMOTION | 비교·짝짓기 | ⑤ | ② | D2→D2→D3→D3→D3 | 핵심 |
| 08 | 원유가 | STRUCTURE_OR_DEVELOPMENT | ㄱㄴㄷㄹ 복수 판단 | ② | ④ | D3→D2→D3→D3→D3 | 핵심 |
| 09 | 원유가 | SPEAKER_ATTITUDE_OR_EMOTION | 판단 근거 | ⑤ | ② | D2→D2→D3→D3→D3 | 핵심 |
| 10 | 원유가 | STRUCTURE_OR_DEVELOPMENT | 구조·흐름 | ③ | ② | D2→D2→D2→D2→D3 | 핵심 |
| 11 | 원유가 | SPEAKER_ATTITUDE_OR_EMOTION | 판단 근거 | ② | ④ | D2→D2→D2→D2→D2 | 핵심 |
| 12 | 원유가 | KEY_WORD_IMAGE_OBJECT_FUNCTION | 부정형 판단 | ① | ④ | D2→D2→D2→D2→D2 | 핵심 |
| 13 | 원유가 | GENRE_FEATURE | ㄱㄴㄷㄹ 복수 판단 | ③ | ⑤ | D2→D2→D2→D3→D3 | 심화 |
| 14 | 원유가 | KEY_WORD_IMAGE_OBJECT_FUNCTION | 학생 반응 평가 | ⑤ | ④ | D2→D2→D2→D2→D2 | 핵심 |
| 15 | 원유가 | THEME_OR_CENTRAL_MEANING | 주제 | ① | ③ | D2→D2→D2→D2→D2 | 핵심 |
| 16 | 원유가 | THEME_OR_CENTRAL_MEANING | <보기> 적용 | ② | ④ | D3→D3→D3→D3→D3 | 심화 |
| 17 | 원유가 | STRUCTURE_OR_DEVELOPMENT | ㄱㄴㄷㄹ 복수 판단 | ② | ④ | D2→D2→D3→D3→D3 | 심화 |
| 18 | 원유가 | EXPRESSION_METHOD_AND_EFFECT | 비교·짝짓기 | ④ | ③ | D2→D3→D3→D2→D2 | 심화 |
| 19 | 원유가 | SPEAKER_ATTITUDE_OR_EMOTION | 추론 | ① | ② | D2→D3→D2→D2→D3 | 핵심 |
| 20 | 원유가 | STRUCTURE_OR_DEVELOPMENT | 비교·짝짓기 | ⑤ | ③ | D2→D2→D3→D3→D3 | 심화 |
| 21 | 조상의 문집 | NARRATION | 표현 효과 | ③ | ② | D2→D2→D2→D2→D2 | 핵심 |
| 22 | 조상의 문집 | CHARACTER | 부정형 판단 | ⑤ | ② | D2→D2→D2→D2→D2 | 핵심 |
| 23 | 조상의 문집 | CHARACTER_PSYCHOLOGY | 부정형 판단 | ④ | ③ | D2→D2→D2→D2→D2 | 핵심 |
| 24 | 조상의 문집 | CHARACTER_PSYCHOLOGY | 판단 근거 | ③ | ② | D2→D2→D3→D3→D3 | 핵심 |
| 25 | 조상의 문집 | SPEAKER_ATTITUDE_OR_EMOTION | 정서·태도 | ① | ② | D2→D2→D2→D2→D3 | 핵심 |
| 26 | 조상의 문집 | CENTRAL_CONFLICT | 판단 근거 | ⑤ | ③ | D2→D2→D2→D2→D2 | 핵심 |
| 27 | 조상의 문집 | CENTRAL_CONFLICT | ㄱㄴㄷㄹ 복수 판단 | ④ | ① | D2→D2→D3→D3→D3 | 핵심 |
| 28 | 조상의 문집 | NARRATION | ㄱㄴㄷㄹ 복수 판단 | ② | ④ | D2→D2→D3→D3→D3 | 핵심 |
| 29 | 조상의 문집 | CENTRAL_CONFLICT | <보기> 적용 | ① | ③ | D2→D2→D2→D3→D3 | 심화 |
| 30 | 조상의 문집 | EXPRESSION_METHOD_AND_EFFECT | 시어·소재 기능 | ③ | ④ | D2→D2→D2→D2→D2 | 핵심 |
| 31 | 조상의 문집 | THEME_OR_CENTRAL_MEANING | ㄱㄴㄷㄹ 복수 판단 | ① | ④ | D2→D2→D3→D3→D3 | 심화 |
| 32 | 조상의 문집 | KEY_WORD_IMAGE_OBJECT_FUNCTION | 부정형 판단 | ③ | ⑤ | D2→D2→D2→D2→D2 | 핵심 |
| 33 | 조상의 문집 | CHARACTER_PSYCHOLOGY | 순서 배열 | ⑤ | ③ | D3→D2→D3→D2→D2 | 핵심 |
| 34 | 조상의 문집 | CHARACTER_PSYCHOLOGY | 학생 반응 평가 | ④ | ① | D2→D2→D2→D2→D2 | 핵심 |
| 35 | 조상의 문집 | CHARACTER | ㄱㄴㄷㄹ 복수 판단 | ③ | ⑤ | D2→D2→D2→D3→D3 | 심화 |
| 36 | 조상의 문집 | THEME_OR_CENTRAL_MEANING | 부정형 판단 | ② | ③ | D2→D3→D3→D3→D3 | 심화 |
| 37 | 조상의 문집 | CENTRAL_CONFLICT | 비교·짝짓기 | ⑤ | ② | D2→D3→D3→D3→D3 | 심화 |
| 38 | 조상의 문집 | CHARACTER_PSYCHOLOGY | 추론 | ④ | ② | D2→D2→D2→D2→D3 | 핵심 |
| 39 | 조상의 문집 | CENTRAL_CONFLICT | ㄱㄴㄷㄹ 복수 판단 | ③ | ⑤ | D3→D2→D3→D3→D3 | 심화 |
| 40 | 조상의 문집 | THEME_OR_CENTRAL_MEANING | 추론 | ② | ③ | D3→D3→D3→D2→D3 | 심화 |
| 41 | 보석 1 | EXPRESSION_METHOD_AND_EFFECT | 부정형 판단 | ① | ② | D2→D2→D2→D2→D2 | 핵심 |
| 42 | 보석 1 | KEY_WORD_IMAGE_OBJECT_FUNCTION | 시어·소재 기능 | ① | ② | D2→D2→D2→D2→D2 | 핵심 |
| 43 | 보석 1 | SPEAKER_ATTITUDE_OR_EMOTION | 판단 근거 | ⑤ | ③ | D2→D2→D3→D3→D3 | 핵심 |
| 44 | 보석 1 | STRUCTURE_OR_DEVELOPMENT | 구조·흐름 | ④ | ① | D2→D2→D2→D2→D2 | 핵심 |
| 45 | 보석 1 | EXPRESSION_METHOD_AND_EFFECT | ㄱㄴㄷㄹ 복수 판단 | ③ | ⑤ | D2→D2→D2→D2→D3 | 핵심 |
| 46 | 보석 1 | KEY_WORD_IMAGE_OBJECT_FUNCTION | ㄱㄴㄷㄹ 복수 판단 | ④ | ⑤ | D2→D2→D3→D3→D2 | 핵심 |
| 47 | 보석 1 | THEME_OR_CENTRAL_MEANING | 추론 | ② | ① | D2→D2→D2→D2→D3 | 핵심 |
| 48 | 보석 1 | STRUCTURE_OR_DEVELOPMENT | 구조·흐름 | ① | ④ | D2→D2→D2→D2→D2 | 핵심 |
| 49 | 보석 1 | EXPRESSION_METHOD_AND_EFFECT | 표현 효과 | ⑤ | ② | D2→D2→D2→D2→D3 | 핵심 |
| 50 | 보석 1 | SPEAKER_ATTITUDE_OR_EMOTION | 부정형 판단 | ② | ④ | D2→D2→D2→D2→D2 | 핵심 |
| 51 | 보석 1 | EXPRESSION_METHOD_AND_EFFECT | <보기> 적용 | ② | ④ | D2→D2→D3→D3→D2 | 핵심 |
| 52 | 보석 1 | KEY_WORD_IMAGE_OBJECT_FUNCTION | 학생 반응 평가 | ③ | ④ | D2→D2→D2→D2→D2 | 핵심 |
| 53 | 보석 1 | THEME_OR_CENTRAL_MEANING | 판단 근거 | ⑤ | ① | D2→D2→D2→D2→D2 | 핵심 |
| 54 | 보석 1 | KEY_WORD_IMAGE_OBJECT_FUNCTION | ㄱㄴㄷㄹ 복수 판단 | ③ | ④ | D2→D2→D3→D3→D3 | 심화 |
| 55 | 보석 1 | KEY_WORD_IMAGE_OBJECT_FUNCTION | 비교·짝짓기 | ④ | ③ | D2→D2→D2→D2→D2 | 핵심 |
| 56 | 보석 1 | EXPRESSION_METHOD_AND_EFFECT | ㄱㄴㄷㄹ 복수 판단 | ③ | ⑤ | D2→D2→D2→D3→D2 | 심화 |
| 57 | 보석 1 | KEY_WORD_IMAGE_OBJECT_FUNCTION | 추론 | ① | ③ | D2→D2→D2→D2→D2 | 핵심 |
| 58 | 보석 1 | STRUCTURE_OR_DEVELOPMENT | ㄱㄴㄷㄹ 복수 판단 | ① | ④ | D3→D3→D3→D3→D2 | 심화 |
| 59 | 보석 1 | KEY_WORD_IMAGE_OBJECT_FUNCTION | ㄱㄴㄷㄹ 복수 판단 | ③ | ⑤ | D2→D2→D2→D3→D3 | 심화 |
| 60 | 보석 1 | THEME_OR_CENTRAL_MEANING | 추론 | ④ | ② | D2→D3→D3→D2→D3 | 심화 |
| 61 | 얼굴(+보석 1) | EXPRESSION_METHOD_AND_EFFECT | 표현 효과 | ⑤ | ③ | D2→D2→D2→D2→D2 | 핵심 |
| 62 | 얼굴(+보석 1) | EXPRESSION_METHOD_AND_EFFECT | ㄱㄴㄷㄹ 복수 판단 | ① | ⑤ | D2→D2→D3→D3→D3 | 핵심 |
| 63 | 얼굴(+보석 1) | KEY_WORD_IMAGE_OBJECT_FUNCTION | 비교·짝짓기 | ② | ③ | D2→D2→D2→D2→D2 | 핵심 |
| 64 | 얼굴(+보석 1) | STRUCTURE_OR_DEVELOPMENT | 비교·짝짓기 | ⑤ | ④ | D2→D2→D3→D3→D3 | 핵심 |
| 65 | 얼굴(+보석 1) | EXPRESSION_METHOD_AND_EFFECT | ㄱㄴㄷㄹ 복수 판단 | ③ | ⑤ | D2→D2→D2→D2→D3 | 핵심 |
| 66 | 얼굴(+보석 1) | SPEAKER_ATTITUDE_OR_EMOTION | 비교·짝짓기 | ② | ① | D2→D2→D2→D2→D3 | 심화 |
| 67 | 얼굴(+보석 1) | COMPARE | 비교·짝짓기 | ④ | ② | D2→D2→D2→D2→D3 | 심화 |
| 68 | 얼굴(+보석 1) | EXPRESSION_METHOD_AND_EFFECT | 표현 효과 | ⑤ | ② | D2→D2→D3→D2→D3 | 핵심 |
| 69 | 얼굴(+보석 1) | STRUCTURE_OR_DEVELOPMENT | 부정형 판단 | ② | ④ | D2→D2→D2→D2→D2 | 핵심 |
| 70 | 얼굴(+보석 1) | THEME_OR_CENTRAL_MEANING | 주제 | ① | ④ | D2→D2→D2→D2→D2 | 핵심 |
| 71 | 얼굴(+보석 1) | EXPRESSION_METHOD_AND_EFFECT | 순서 배열 | ④ | ⑤ | D2→D2→D2→D2→D2 | 핵심 |
| 72 | 얼굴(+보석 1) | STRUCTURE_OR_DEVELOPMENT | ㄱㄴㄷㄹ 복수 판단 | ③ | ⑤ | D2→D2→D2→D3→D3 | 심화 |
| 73 | 얼굴(+보석 1) | KEY_WORD_IMAGE_OBJECT_FUNCTION | 학생 반응 평가 | ② | ① | D2→D2→D2→D2→D2 | 핵심 |
| 74 | 얼굴(+보석 1) | COMPARE | ㄱㄴㄷㄹ 복수 판단 | ① | ⑤ | D2→D2→D3→D3→D3 | 핵심 |
| 75 | 얼굴(+보석 1) | COMPARE | 부정형 판단 | ④ | ⑤ | D2→D2→D3→D2→D2 | 핵심 |
| 76 | 얼굴(+보석 1) | EXPRESSION_METHOD_AND_EFFECT | <보기> 적용 | ⑤ | ① | D3→D3→D4→D4→D3 | 심화 |
| 77 | 얼굴(+보석 1) | KEY_WORD_IMAGE_OBJECT_FUNCTION | 비교·짝짓기 | ① | ④ | D3→D2→D3→D2→D2 | 심화 |
| 78 | 얼굴(+보석 1) | EXPRESSION_METHOD_AND_EFFECT | ㄱㄴㄷㄹ 복수 판단 | ② | ④ | D3→D3→D4→D3→D3 | 심화 |
| 79 | 얼굴(+보석 1) | SPEAKER_ATTITUDE_OR_EMOTION | 추론 | ④ | ② | D2→D2→D3→D2→D3 | 심화 |
| 80 | 얼굴(+보석 1) | THEME_OR_CENTRAL_MEANING | 추론 | ⑤ | ② | D2→D2→D2→D2→D2 | 핵심 |

## 4. 작품별 난이도 (5차)

| 작품 | 하 | 중 |
|---|---|---|
| 원유가 | 8 | 12 |
| 조상의 문집 | 8 | 12 |
| 보석 1 | 13 | 7 |
| 얼굴(+보석 1) | 9 | 11 |

## 5. 5차 검수자 지적 (남은 것)
- 10번 (e): Options 1-4 end without terminal punctuation (also items 19, 25, 38), and option 5 ('46행에서 서울로 떠날 뜻을 밝힌다') is a throwaway distractor nobody would pick.
- 38번 (c): Both parts are already given away by items 25/37 (Myeongjun's hidden 'distant great-grandfather' thought, and 'no value/all Hanja' as the first stated reason before cost); a student who solved 37 reads 38 off it.
- 60번 (c): The first half of the key ('눈물과 나란히 남기를 바라는 것의 예') is a near-paraphrase of item 48's key option, and the second half restates items 49/53, so it can be read off sibling items.
- 65번 (e): Statement ㄱ uses the catch-all wording '감각이나 대상이 다른 것으로 옮겨 가거나 바뀌는 표현' to cover two different devices (sensory transfer in ㉠, transformation in ㉤); it reads as engineered to be true rather than as a natural exam statement.
- 79번 (c): '스스로 = 대상이 소멸을 주체적으로 택함' repeats item 50 option 1 and item 43 statement ㄴ word for word, and '서둘러 = 일상으로 돌아감' repeats item 72 statement ㄹ and item 64 option 5, so the key can be put together from sibling items.
- 반복 출제: 「보석 1」은 13행에 40문항(41~80)이 걸려 일부 요점이 여러 문항에 되풀이됨. 「원유가」 '상상 속 등용'(7개 문항), 「조상의 문집」 '비용 대 가치'(6개 문항).

## 6. 원문·출처 기록
- 원문: 학교 보충자료 스캔(Drive `11lLizX3YOF1by_Dc8mSlWL13vsNMfPHn`, `1zPTwhKzJ_y0Dh0AAX0iM1e8BcPksYxnY`)을 줄 단위로 대조해 `quality/source/KOR_SOURCE_TEXT_REGISTRY_2026_V1.0.yaml`에 SHA 고정. 충돌 해결 내역은 `POINT_MAP.md`.
- 「원유가」 5행 '증암절벽'은 인쇄 그대로(층암절벽의 오식으로 보임). '(중략)'은 34행으로 셈하고 학생용에 각주로 표시.
- 현대 작품 3편 원문은 학교 프린트 그대로 학습용으로만 실음(공개 배포 금지).
- 문항별 출처: 전 문항 AI_ORIGINAL (`items.yaml` provenance). 학평 평가 축 참고 문항(내신 변형 축): 4(지칭), 21(서술상 특징), 23(행동-심리), 36(<보기> 세태), 41·74(표현 공통점), 69·70(햇빛→살 ≠ 생명력 회복) 등 — 문장·선지는 새로 작성.

## 7. 산출물
- 학생용 PDF(검토용 초안, 정답표 포함): 스크래치패드 `final/KOR-N-FINAL-LIT4-20261128_DRAFT_PREVIEW.pdf`
- 해설 PDF: `final/KOR-N-FINAL-LIT4-20261128_SOLUTIONS_DRAFT_PREVIEW.pdf`
- 선지별 정답·근거(내부 검수 자료): `EXPLANATIONS.md`, `items.yaml`의 judgments
- 독립 재풀이 원자료: `blind_round1~5/`, 최종 `blind_review.yaml`
- 출제 포인트 지도: `POINT_MAP.md` · 제작 이력: `authoring/`(part1~4, revisions~revisions6, build.py, finalize.py)
