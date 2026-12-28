# 사내 MCP 서버 승인 대장 템플릿

사내에서 사용을 승인한 MCP 서버, 소유자·승인자, 접근 가능한 데이터 등급, 도구별 권한 등급을 한 파일로 관리하고 CI에서 검증하기 위한 템플릿입니다.

## 파일 구성

| 파일 | 용도 |
|---|---|
| [mcp-registry.schema.json](mcp-registry.schema.json) | 승인 대장 JSON Schema |
| [mcp-registry.example.json](mcp-registry.example.json) | 검증 통과 샘플 대장 |

## 등급 정의

도구 권한 등급:

| 등급 | 의미 |
|---|---|
| 1 | 읽기 |
| 2 | 생성 |
| 3 | 수정 |
| 4 | 외부 전송 |
| 5 | 관리자 |

데이터 등급(서버가 접근할 수 있는 가장 민감한 데이터):

| 등급 | 의미 |
|---|---|
| 1 | 공개 |
| 2 | 사내 일반 |
| 3 | 소스코드·설계 |
| 4 | 개인정보·운영 DB |

## 검증 규칙 (`ai-gov validate-registry`)

- 모든 서버는 `status`가 `approved`여야 하고, 승인자(`approver`)가 명시돼야 합니다. 미승인 서버가 대장에 있으면 위반입니다.
- 데이터 4등급 서버는 권한 2등급(생성)까지만 허용합니다. 수정·외부 전송·관리자 도구가 있으면 위반입니다.
- 데이터 3등급 서버는 권한 3등급(수정)까지만 허용합니다. 외부 전송·관리자 도구가 있으면 위반입니다.
- 권한 등급은 1~5, 데이터 등급은 1~4 범위여야 하며, 필수 필드 누락과 서버·도구 이름 중복도 위반입니다.

```bash
ai-gov validate-registry templates/mcp-registry/mcp-registry.example.json
ai-gov validate-registry path/to/your-registry.json --format json
```

위반이 있으면 종료 코드 1을 반환하므로, 대장 변경 PR의 CI 게이트로 사용할 수 있습니다.

## 관련 글

- [사내 시스템 MCP 권한·감사 설계](https://devjun.net/mcp-permission-audit-design/?utm_source=github&utm_medium=readme&utm_campaign=ai_gov)
