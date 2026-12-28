# AI 거버넌스 체크리스트 v1

7대 점검 영역의 항목 목록입니다. 기계 판독용 원본은 [checklist.json](checklist.json)이며,
`ai-gov score-checklist`로 영역별 충족률과 미충족 필수 항목을 계산합니다.

> 법률 자문이 아닙니다. 기준일 2026-12-28. 조직 규모와 서비스 형태에 맞게 항목을 조정하세요.

상태 값: `done`(완료) / `partial`(부분 완료, 절반 점수) / `not_done`(미완료) /
`not_applicable`(해당 없음, 분모에서 제외). 필수 항목은 `done`이 아니면 미충족으로 집계됩니다.

## AI 기본법 제31조 (`ai-basic-act-art31`)

| 항목 ID | 점검 항목 | 필수 | 예시 상태 |
|---|---|---|---|
| `art31-notice-copy` | 약관·온보딩·UI 배너 사전 고지 문구 적용 | 예 | `done` |
| `art31-generated-label` | 일반 생성물 표시(라벨·메타데이터) 적용 | 예 | `done` |
| `art31-deepfake-distinction` | 딥페이크/합성물 구분 기준과 별도 표시 적용 | 예 | `done` |
| `art31-copy-review-cycle` | 고지 문구 기준일·개정 이력 관리 | 아니오 | `partial` |

## 섀도우 AI 인벤토리 (`shadow-ai-inventory`)

| 항목 ID | 점검 항목 | 필수 | 예시 상태 |
|---|---|---|---|
| `shadow-survey` | 구성원 AI 도구 사용 현황 조사 실시 | 예 | `done` |
| `shadow-approved-list` | 승인 도구 목록 게시와 신청 경로 운영 | 예 | `done` |
| `shadow-enterprise-accounts` | 데이터 3등급 이상 업무의 엔터프라이즈 계정 전환 | 예 | `done` |
| `shadow-quarterly-resurvey` | 분기별 재조사 일정 운영 | 아니오 | `not_done` |

## 벤더·개인정보 (`vendor-privacy`)

| 항목 ID | 점검 항목 | 필수 | 예시 상태 |
|---|---|---|---|
| `vendor-training-optout` | 벤더 계약의 학습 사용 제외 조건 확인 | 예 | `done` |
| `vendor-retention` | 데이터 보존 기간·삭제 조건 확인 | 예 | `done` |
| `vendor-subprocessors` | 하위 처리자·데이터 소재지 확인 | 아니오 | `partial` |
| `vendor-dpa` | 개인정보 처리 위탁 계약 체결 | 예 | `done` |

## MCP·에이전트 권한 (`mcp-agent-permissions`)

| 항목 ID | 점검 항목 | 필수 | 예시 상태 |
|---|---|---|---|
| `mcp-registry` | MCP 서버 승인 대장 운영과 승인자 지정 | 예 | `done` |
| `mcp-permission-levels` | 도구 권한 1~5등급 분류와 데이터 등급 대조 | 예 | `done` |
| `mcp-human-approval` | 외부 전송·관리자 도구의 사람 승인 절차 | 예 | `done` |
| `mcp-registry-ci` | 승인 대장 변경 시 CI 검증 게이트 적용 | 아니오 | `done` |

## 데이터 등급 (`data-classification`)

| 항목 ID | 점검 항목 | 필수 | 예시 상태 |
|---|---|---|---|
| `data-class-definition` | 데이터 1~4등급 정의와 예시 게시 | 예 | `done` |
| `data-class-labeling` | 주요 데이터셋·문서 등급 표시 | 아니오 | `partial` |
| `data-class-egress` | 등급별 외부 입력·반출 기준 적용 | 예 | `done` |
| `data-class-masking` | 개인정보 마스킹·가명처리 절차 운영 | 예 | `done` |

## 운영·로그 (`operations-logging`)

| 항목 ID | 점검 항목 | 필수 | 예시 상태 |
|---|---|---|---|
| `ops-audit-log` | 도구 호출·승인 이력 감사 로그 기록 | 예 | `done` |
| `ops-log-retention` | 로그 보존 기간과 접근 권한 기준 | 예 | `done` |
| `ops-cost-monitoring` | 사용량·비용 모니터링과 상한 알림 | 아니오 | `not_done` |
| `ops-model-change` | 모델·벤더 변경 시 재검증 절차 | 아니오 | `not_applicable` |

## 사고 대응 (`incident-response`)

| 항목 ID | 점검 항목 | 필수 | 예시 상태 |
|---|---|---|---|
| `incident-contact` | AI 관련 사고 접수 경로와 담당자 지정 | 예 | `done` |
| `incident-data-leak` | 미승인 도구 입력 시 범위 확인·삭제 요청 절차 | 예 | `done` |
| `incident-label-report` | 생성물 표시 관련 신고·삭제 요청 절차 | 아니오 | `partial` |
| `incident-drill` | 연 1회 사고 대응 점검 훈련 | 아니오 | `not_done` |
