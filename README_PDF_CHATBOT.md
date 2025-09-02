# 📚 회사 내부 문서 기반 이슈/해결안 Q&A 챗봇

회사 내부 PDF 문서를 기반으로 이슈와 해결안에 대해 질문-답변을 제공하는 AI 챗봇입니다.

## 🚀 주요 기능

- **PDF 문서 처리**: GCS 버킷에서 PDF 파일을 자동으로 로드하고 텍스트 추출
- **문단 단위 분할**: 이슈/해결안 단위로 텍스트를 분할하여 정확한 검색 지원
- **벡터 검색**: Solar API를 이용한 임베딩 생성 및 Chroma 벡터DB 저장
- **지능형 Q&A**: Solar LLM을 활용한 자연어 질문-답변
- **Redis 기반 대화 기록**: 기존 Redis 인프라를 활용한 대화 기록 관리
- **Streamlit 웹 인터페이스**: 사용자 친화적인 웹 UI

## 🏗️ 시스템 아키텍처

```
GCS 버킷 → PDF 파일 로드 → 텍스트 추출 → 문단 분할
    ↓
Solar 임베딩 API → 벡터 생성 → Chroma 벡터DB 저장
    ↓
사용자 질문 → 벡터 검색 → 관련 문서 추출 → Solar LLM 답변 생성
```

## 📋 사전 요구사항

### 1. 환경 변수 설정

`.env` 파일을 생성하고 다음 변수들을 설정하세요:

```bash
# Solar API 키 (Upstage)
UPSTAGE_API_KEY=your_upstage_api_key_here

# Google Cloud Storage 설정
GCS_BUCKET_NAME=your_gcs_bucket_name_here

# Google Cloud 인증 (서비스 계정 키 파일 경로)
GOOGLE_APPLICATION_CREDENTIALS=path/to/your/service-account-key.json

# Redis 설정 (기존 설정 유지)
REDIS_URL=redis://:ssacgang@34.64.99.125:6379/0
```

### 2. 필요한 패키지 설치

```bash
pip install -r requirements.txt
```

### 3. Google Cloud 설정

1. Google Cloud 프로젝트 생성
2. Cloud Storage API 활성화
3. 서비스 계정 생성 및 키 다운로드
4. GCS 버킷 생성 및 PDF 파일 업로드

## 🛠️ 설치 및 실행

### 1. 환경 설정 확인

```bash
python setup_and_run.py
```

이 스크립트는 다음을 확인합니다:
- 환경 변수 설정
- PDF 처리 기능
- 임베딩 서비스
- 벡터 데이터베이스
- 챗봇 기능

### 2. Streamlit 앱 실행

```bash
streamlit run app_pdf_chatbot.py
```

## 📖 사용법

### 1. PDF 문서 처리

1. GCS 버킷에 PDF 파일 업로드
2. Streamlit 앱에서 "PDF 챗봇 초기화" 클릭
3. "PDF 문서 처리" 클릭하여 벡터DB 구축

### 2. 질문-답변

1. "PDF 문서 Q&A" 모드 선택
2. 이슈나 해결안에 대한 질문 입력
3. AI가 관련 문서를 검색하여 답변 제공

### 3. 관련 이슈 검색

1. 사이드바에서 검색할 주제 입력
2. "검색" 버튼 클릭
3. 관련 이슈 목록 확인

## 📁 파일 구조

```
chatbot_redis/
├── app_pdf_chatbot.py          # 메인 Streamlit 앱
├── pdf_processor.py            # PDF 처리 및 GCS 연동
├── embedding_service.py        # Solar API 임베딩 서비스
├── vector_database.py          # Chroma 벡터DB 관리
├── issue_chatbot.py            # 챗봇 메인 로직
├── setup_and_run.py            # 설정 및 테스트 스크립트
├── utils_redis.py              # Redis 유틸리티 (기존)
├── app_redis.py                # 기존 Redis 챗봇
├── requirements.txt            # 의존성 패키지
└── env_template.txt            # 환경 변수 템플릿
```

## 🔧 주요 모듈 설명

### PDFProcessor
- GCS 버킷에서 PDF 파일 로드
- PyPDF2를 이용한 텍스트 추출
- 문단 단위 텍스트 분할

### SolarEmbeddingService
- Solar API를 이용한 임베딩 생성
- 배치 처리 지원
- 에러 핸들링

### VectorDatabase
- Chroma 벡터DB 관리
- 문서 저장 및 검색
- 컬렉션 관리

### IssueChatbot
- 질문-답변 메인 로직
- 벡터 검색 + LLM 조합
- 관련 이슈 검색

## 🎯 사용 예시

### 질문 예시
- "시스템 장애 발생 시 대응 절차는 무엇인가요?"
- "데이터베이스 연결 오류는 어떻게 해결하나요?"
- "사용자 인증 문제 해결 방법을 알려주세요."
- "지난번 프로젝트에서 발생했던 이슈와 해결 방안을 알려줘"

### 답변 특징
- 관련 문서 기반 정확한 답변
- 이슈와 해결안 명확히 구분
- 출처 문서 정보 포함
- 한국어 답변 + 🍀 이모지

## 🚨 주의사항

1. **API 키 보안**: `.env` 파일을 `.gitignore`에 추가하여 API 키 보호
2. **GCS 권한**: 서비스 계정에 적절한 GCS 읽기 권한 부여
3. **메모리 사용량**: 대용량 PDF 파일 처리 시 메모리 사용량 주의
4. **API 제한**: Solar API 사용량 제한 확인

## 🔍 문제 해결

### 일반적인 문제

1. **PDF 파일을 찾을 수 없음**
   - GCS 버킷명 확인
   - 서비스 계정 권한 확인
   - PDF 파일 확장자 확인 (.pdf)

2. **임베딩 생성 실패**
   - UPSTAGE_API_KEY 확인
   - 네트워크 연결 확인
   - API 사용량 제한 확인

3. **벡터DB 연결 실패**
   - ChromaDB 설치 확인
   - 디스크 공간 확인
   - 권한 문제 확인

## 📞 지원

문제가 발생하면 다음을 확인해주세요:
1. 환경 변수 설정
2. API 키 유효성
3. 네트워크 연결
4. 로그 메시지

## 🎉 완성!

이제 회사 내부 문서를 기반으로 한 전문적인 이슈/해결안 Q&A 챗봇을 사용할 수 있습니다! 🍀
