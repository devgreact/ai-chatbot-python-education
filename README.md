# AI Chat Studio Python

프로그래밍 경험이 없는 교육생을 위한 **137시간 AI 챗봇 및 AI 에이전트 개발 교육** 프로젝트입니다.
Python과 Streamlit으로 하나의 AI 챗봇 서비스를 처음부터 단계적으로 발전시키고, 최종적으로 인터넷에 배포합니다.

## 프로젝트 정보

| 항목          | 내용                      |
| ------------- | ------------------------- |
| 교육 시간     | 137시간                   |
| 교육 방식     | 프로젝트 기반 실습        |
| 개발 언어     | Python 3.12               |
| 화면 개발     | Streamlit                 |
| AI 모델       | Anthropic Claude          |
| AI 프레임워크 | LangChain, LangGraph      |
| 데이터베이스  | Supabase PostgreSQL       |
| 배포          | Streamlit Community Cloud |

## 브랜치 구성

각 브랜치는 이전 단계까지의 코드를 모두 포함하며, 브랜치마다 실행 가능한 프로젝트입니다.

| 브랜치 | 교육 단원                         | 시간 |
| ------ | --------------------------------- | ---- |
| 01     | 환경 구축 + AI 기초 + Git 기초    | 8    |
| 02     | Python 기초 I                     | 9    |
| 03     | Python 기초 II                    | 10   |
| 04     | Streamlit 챗봇 UI                 | 7    |
| 05     | Claude API 직접 호출              | 7    |
| 06     | Prompt + Context Engineering      | 6    |
| 07     | Streaming                         | 4    |
| 08     | LangChain 전환                    | 7    |
| 09     | Conversation Memory               | 4    |
| 10     | Supabase 대화 저장                | 9    |
| 11     | Structured Output + Generative UI | 6    |
| 12     | Tool Calling                      | 5    |
| 13     | RAG                               | 11   |
| 14     | Multimodal (선택)                 | 2    |
| 15     | Workflow + LangGraph              | 5    |
| 16     | AI Agent + Sub-Agent              | 7    |
| 17     | AgentOps + Evaluation             | 4    |
| 18     | MCP (강사 시연)                   | 2    |
| 19     | 최종 프로젝트                     | 19   |
| 20     | 배포 + 시연                       | 5    |
| 합계   |                                   | 137  |

## 브랜치 사용 방법

특정 단원의 코드를 보려면 해당 브랜치로 이동합니다.

- 브랜치 이동: `git switch 02`
- 현재 브랜치 확인: `git branch`

## 보안 주의

API Key와 비밀번호는 절대 Git에 올리지 않습니다. `.env`, `.streamlit/secrets.toml` 파일은 `.gitignore`로 제외되어 있습니다.

## 단원별 교재

각 브랜치의 교육이 끝날 때마다 아래에 해당 단원의 교재가 추가됩니다.
