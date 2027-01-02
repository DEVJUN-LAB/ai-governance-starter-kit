# ai-governance-starter-kit

[![CI](https://github.com/DEVJUN-LAB/ai-governance-starter-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/DEVJUN-LAB/ai-governance-starter-kit/actions/workflows/ci.yml)

AI 거버넌스를 처음 도입하는 조직이 바로 복사해 쓸 수 있는 템플릿과, 그 템플릿을 CI에서 검증하는 CLI(`ai-gov`)입니다. AI 기본법 제31조 사전 고지·생성물 표시 문안, 사내 MCP 서버 승인 대장, 섀도우 AI 현황 조사·정책, 7대 영역 거버넌스 체크리스트를 담고 있으며, Python 3.11+ 표준 라이브러리만으로 동작합니다(외부 런타임 의존성 0개).

## 무엇을 검증하는가

- **MCP 승인 대장** (`ai-gov validate-registry`): 미승인 서버, 승인자 누락, 데이터 등급 대비 과도한 도구 권한(데이터 4등급에 수정·외부 전송·관리자, 데이터 3등급에 외부 전송·관리자), 등급 범위 밖 값, 필수 필드 누락을 위반으로 보고합니다.
- **거버넌스 체크리스트** (`ai-gov score-checklist`): 7대 영역별 충족률(%)과 미충족 필수 항목을 계산합니다. `partial`은 절반 점수이되 필수 항목으로는 미충족으로 집계하고, `not_applicable`은 분모에서 제외합니다.

## 템플릿 목록

| 템플릿 | 내용 | 검증 |
|---|---|---|
| [templates/ai-basic-act-art31/](templates/ai-basic-act-art31/) | 사전 고지 문구(약관·온보딩·UI 배너), 생성물 표시 메타데이터 JSON 예시(일반 생성물 vs 딥페이크/합성물 구분), 딥페이크 체크리스트 | 문서 템플릿 |
| [templates/mcp-registry/](templates/mcp-registry/) | MCP 서버 승인 대장 JSON Schema와 샘플(도구 권한 1~5등급, 데이터 1~4등급) | `ai-gov validate-registry` |
| [templates/shadow-ai/](templates/shadow-ai/) | 20~200인 조직 섀도우 AI 현황 조사표(Markdown/CSV), 데이터 등급별 허용·전환·차단 정책 표 | 문서 템플릿 |
| [templates/checklist-v1/](templates/checklist-v1/) | 7대 영역(AI 기본법 제31조, 섀도우 AI 인벤토리, 벤더·개인정보, MCP·에이전트 권한, 데이터 등급, 운영·로그, 사고 대응) 체크리스트 Markdown + JSON | `ai-gov score-checklist` |

## 설치와 사용법

```bash
git clone https://github.com/DEVJUN-LAB/ai-governance-starter-kit.git
cd ai-governance-starter-kit
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"   # 개발 도구 포함 설치

# MCP 승인 대장 검증 (위반 시 exit 1)
ai-gov validate-registry templates/mcp-registry/mcp-registry.example.json
ai-gov validate-registry path/to/your-registry.json --format json

# 체크리스트 채점 (미충족 필수 항목이 있으면 exit 1)
ai-gov score-checklist templates/checklist-v1/checklist.json
ai-gov score-checklist path/to/your-checklist.json --format json
```

종료 코드 규칙:

- `validate-registry`: 위반 0건이면 0, 위반이 있거나 파일·JSON 오류면 1 (오류는 stderr 출력)
- `score-checklist`: 필수 항목이 모두 `done`이면 0, 미충족 필수 항목(`partial` 포함)이 있거나 파일·JSON 오류면 1

라이브러리로도 사용할 수 있습니다.

```python
from pathlib import Path

from ai_governance_kit import score_checklist_file, validate_registry_file

report = validate_registry_file(Path("templates/mcp-registry/mcp-registry.example.json"))
assert report.passed

score = score_checklist_file(Path("templates/checklist-v1/checklist.json"))
print(score.overall_percent, score.missing_required)
```

## 테스트 실행

```bash
ruff check .
mypy --strict src
pytest -v --cov=ai_governance_kit
```

## 적용 한계

- 이 저장소의 문안·정책 템플릿은 법률 자문이 아닙니다. 기준일은 2026-12-28이며, 법령·시행령·고시 개정과 서비스 형태에 따라 조정하고 적용 전 법무 검토를 거쳐야 합니다.
- 등급 정의와 검증 규칙은 출발점입니다. 조직의 데이터 분류 기준, 승인 절차, 벤더 계약 조건에 맞게 규칙을 조정하세요.
- 체크리스트 충족률은 자기 신고 상태(`status`) 기준 계산이며, 실제 운영 상태를 자동으로 확인하지 않습니다.

보안 제보 절차는 [SECURITY.md](SECURITY.md), 변경 이력은 [CHANGELOG.md](CHANGELOG.md)에 정리되어 있습니다.

## 관련 글

- [AI 거버넌스 카테고리](https://devjun.net/category/technology/development/ai/ai-governance/?utm_source=github&utm_medium=readme&utm_campaign=ai_gov)
- [AI 거버넌스 콘텐츠 시리즈 공지](https://devjun.net/ai-governance-content-series/?utm_source=github&utm_medium=readme&utm_campaign=ai_gov)
- [AI 기본법 제31조 사전 고지·표시·과태료](https://devjun.net/ai-basic-act-article31-generative-ai-notice/?utm_source=github&utm_medium=readme&utm_campaign=ai_gov)
- [사내 시스템 MCP 권한·감사 설계](https://devjun.net/mcp-permission-audit-design/?utm_source=github&utm_medium=readme&utm_campaign=ai_gov)
- [사내 MCP 서버·코딩 에이전트 승인 목록과 권한 통제 설계 가이드](https://devjun.net/mcp-server-approval-list-permission-control/?utm_source=github&utm_medium=readme&utm_campaign=ai_gov)

## Contact & License

- DEVJUN (`devjun@devjun.net`)
- [MIT License](LICENSE)
