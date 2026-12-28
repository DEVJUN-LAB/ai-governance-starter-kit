# AI 기본법 제31조 사전 고지·표시 템플릿

생성형 AI를 활용한 SaaS·SI 서비스에서 이용자에게 사전 고지하고, 생성물에 표시를 남기기 위한 문안·메타데이터 템플릿 모음입니다.

> 이 템플릿은 법률 자문이 아닙니다. 기준일은 2026-12-28이며, 법령·시행령·고시의 최신 내용과 서비스 형태(고영향 AI 해당 여부, 생성물 유형)에 따라 문안을 조정하고, 적용 전에는 법무 검토를 거쳐야 합니다.

## 파일 구성

| 파일 | 용도 |
|---|---|
| [notice-copy.md](notice-copy.md) | 약관·온보딩·UI 배너용 사전 고지 문안 예시 |
| [generated-content-metadata.example.json](generated-content-metadata.example.json) | 생성물 표시 메타데이터 JSON 예시(일반 생성물 vs 딥페이크/합성물 구분 필드 포함) |
| [deepfake-checklist.md](deepfake-checklist.md) | 딥페이크·합성물 구분 및 표시 점검 체크리스트 |

## 사용 순서

1. 서비스가 생성형 AI를 사용하는 지점(답변 생성, 문서 초안, 이미지·음성 합성 등)을 목록화합니다.
2. [notice-copy.md](notice-copy.md)에서 접점에 맞는 문안을 골라 서비스명·기능명·문의 경로를 채웁니다.
3. 생성물을 저장·전송할 때 [generated-content-metadata.example.json](generated-content-metadata.example.json) 구조로 표시 메타데이터를 함께 남깁니다.
4. 실존 인물·음성·영상을 합성하는 기능이 있으면 [deepfake-checklist.md](deepfake-checklist.md)로 구분·표시 방식을 점검합니다.

## 관련 글

- [AI 기본법 제31조 사전 고지·표시·과태료](https://devjun.net/ai-basic-act-article31-generative-ai-notice/?utm_source=github&utm_medium=readme&utm_campaign=ai_gov)
