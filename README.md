# 📄 PDF 문서 Q&A 챗봇

회사 내부 문서를 기반으로 한 이슈/해결안 Q&A 챗봇입니다. Google Cloud Storage에 저장된 PDF 문서들을 자동으로 처리하고, Upstage Solar LLM을 활용하여 자연어로 질문에 답변합니다.

## 🚀 빠른 시작

### 1. 의존성 설치
```bash
pip install -r requirements.txt
```

### 2. 환경변수 설정
```bash
cp env_template.txt .env
# .env 파일을 편집하여 실제 값들 입력
```

### 3. 애플리케이션 실행
```bash
streamlit run app_pdf_chatbot.py
```

## ⚙️ 설정

### 필요한 API 키 및 서비스:
- **Upstage API**: Solar LLM 및 임베딩 모델 사용
- **Google Cloud**: GCS에서 PDF 문서 로드
- **Redis**: 대화 기록 저장 (선택사항)

### 환경변수:
| 변수명 | 설명 | 예시 |
|--------|------|------|
| `UPSTAGE_API_KEY` | Upstage API 키 | `up_xxxxxxxxxxxxx` |
| `GCS_BUCKET_NAME` | Google Cloud Storage 버킷명 | `my-pdf-bucket` |
| `GOOGLE_APPLICATION_CREDENTIALS` | GCS 서비스 계정 JSON 파일 경로 | `./service-account.json` |
| `REDIS_URL` | Redis 연결 URL (선택사항) | `redis://localhost:6379/0` |

## 📋 사용법

### 1. 시스템 초기화
- 사이드바에서 "🚀 시스템 초기화" 버튼 클릭
- PDF 챗봇 시스템이 초기화됩니다

### 2. 문서 업로드
- "📄 문서 업로드" 버튼 클릭
- GCS 버킷의 모든 PDF 파일이 자동으로 처리되어 벡터DB에 저장됩니다

### 3. 질문하기
- 채팅창에서 PDF 문서에 대해 질문
- 관련 문서를 검색하여 자동으로 답변을 생성합니다

## 🛠️ 기술 스택

- **Frontend**: Streamlit
- **LLM**: Upstage Solar
- **Embedding**: Upstage Solar Embedding (solar-embedding-1-large)
- **Vector DB**: ChromaDB
- **Storage**: Google Cloud Storage
- **Cache**: Redis (선택사항)
- **PDF Processing**: PyPDF2

## 📁 프로젝트 구조

```
chatbot_redis/
├── app_pdf_chatbot.py          # 메인 Streamlit 애플리케이션
├── pdf_processor.py            # PDF 문서 처리 모듈
├── embedding_service.py        # 임베딩 생성 서비스
├── vector_database.py          # 벡터 데이터베이스 관리
├── issue_chatbot.py           # 챗봇 핵심 로직
├── utils_redis.py             # Redis 유틸리티
├── setup_and_run.py           # 설정 및 테스트 스크립트
├── requirements.txt           # Python 의존성
├── env_template.txt           # 환경변수 템플릿
└── README.md                  # 프로젝트 문서
```

## 🔧 개발 및 테스트

### 전체 시스템 테스트
```bash
python setup_and_run.py
```

### 개별 컴포넌트 테스트
```python
# PDF 처리 테스트
from pdf_processor import PDFProcessor
processor = PDFProcessor()
documents = processor.process_all_pdfs()

# 임베딩 서비스 테스트
from embedding_service import UpstageEmbeddingService
service = UpstageEmbeddingService()
embedding = service.create_embedding("테스트 텍스트")

# 챗봇 테스트
from issue_chatbot import IssueChatbot
chatbot = IssueChatbot()
answer = chatbot.ask_question("질문 내용")
```

## 🔒 보안 주의사항

- `.env` 파일은 절대 Git에 커밋하지 마세요
- 서비스 계정 JSON 파일은 안전한 위치에 보관하세요
- API 키는 정기적으로 갱신하세요
- 프로덕션 환경에서는 Redis 인증을 설정하세요

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 지원

문제가 발생하거나 질문이 있으시면 이슈를 생성해주세요.
