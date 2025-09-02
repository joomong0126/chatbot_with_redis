"""
회사 내부 문서 기반 이슈/해결안 Q&A 챗봇 - Streamlit 앱
PDF 처리, 벡터 검색, Solar LLM을 활용한 종합 챗봇 시스템
"""

import streamlit as st
import os
from dotenv import load_dotenv
from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import ChatMessage
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_upstage import ChatUpstage

# 커스텀 모듈 import
from pdf_processor import PDFProcessor, split_text_into_paragraphs
from embedding_service import UpstageEmbeddingService
from vector_database import VectorDatabase
from issue_chatbot import IssueChatbot
from utils_redis import init_conversation, print_conversation, StreamHandler

# 환경 변수 로드
load_dotenv()

# 페이지 설정
st.set_page_config(
    page_title="PDF 문서 Q&A",
    page_icon="📄",
    layout="centered"
)

st.title("📄 PDF 문서 Q&A")
st.markdown("---")

# Redis 설정
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# LANGCHAIN 설정
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "PDF_Issue_Chatbot"

# 세션 상태 초기화
if "store" not in st.session_state:
    st.session_state["store"] = dict()

if "pdf_chatbot" not in st.session_state:
    st.session_state["pdf_chatbot"] = None

if "vector_db_initialized" not in st.session_state:
    st.session_state["vector_db_initialized"] = False



def initialize_pdf_chatbot():
    """PDF 챗봇 초기화"""
    try:
        if st.session_state["pdf_chatbot"] is None:
            with st.spinner("🔄 PDF 챗봇을 초기화하는 중..."):
                st.session_state["pdf_chatbot"] = IssueChatbot()
                st.session_state["vector_db_initialized"] = True
            st.success("✅ PDF 챗봇 초기화 완료!")
        return True
    except Exception as e:
        st.error(f"❌ PDF 챗봇 초기화 실패: {e}")
        return False

def process_pdf_documents():
    """PDF 문서 처리 및 벡터DB 구축"""
    try:
        with st.spinner("🔄 PDF 문서를 처리하는 중..."):
            # PDF 처리기 초기화 (환경변수에서 서비스 계정 파일 경로 가져오기)
            processor = PDFProcessor()
            
            # 모든 PDF 파일 처리
            documents = processor.process_all_pdfs()
            
            if not documents:
                st.warning("⚠️ 처리할 PDF 파일이 없습니다.")
                return False
            
            # 각 문서를 문단 단위로 분할
            all_paragraphs = []
            for file_name, text in documents.items():
                paragraphs = split_text_into_paragraphs(text)
                for idx, para in enumerate(paragraphs):
                    all_paragraphs.append({
                        'file_name': file_name,
                        'paragraph_id': f"{file_name}_para{idx}",
                        'content': para
                    })
            
            # 임베딩 생성
            embedding_service = UpstageEmbeddingService()
            paragraphs_with_embeddings = embedding_service.create_embeddings_for_paragraphs(all_paragraphs)
            
            # 벡터DB에 저장
            vector_db = VectorDatabase()
            success = vector_db.add_documents(paragraphs_with_embeddings)
            
            if success:
                st.success(f"✅ {len(paragraphs_with_embeddings)}개 문단을 벡터DB에 저장했습니다!")
                return True
            else:
                st.error("❌ 벡터DB 저장에 실패했습니다.")
                return False
                
    except Exception as e:
        st.error(f"❌ PDF 문서 처리 중 오류 발생: {e}")
        return False

# 사이드바
with st.sidebar:
    st.header("⚙️ 설정")
    
    # PDF 챗봇 초기화
    if st.button("🚀 시스템 초기화", type="primary"):
        initialize_pdf_chatbot()
    
    # PDF 문서 처리
    if st.button("📄 문서 업로드"):
        if st.session_state["pdf_chatbot"] is None:
            st.warning("⚠️ 먼저 시스템을 초기화해주세요.")
        else:
            process_pdf_documents()
    
    # 대화 기록 초기화
    if st.button("🗑️ 대화 초기화"):
        st.session_state["messages"] = []
        st.rerun()
    
    st.markdown("---")
    
    # 상태 표시
    if st.session_state["pdf_chatbot"]:
        stats = st.session_state["pdf_chatbot"].get_database_stats()
        st.success(f"✅ 준비 완료 ({stats.get('document_count', 0)}개 문서)")
    else:
        st.info("💡 '시스템 초기화' 버튼을 눌러주세요")

# 메인 컨텐츠
st.subheader("💬 질문하기")

# 대화 초기화
init_conversation()
print_conversation()

# 사용자 입력
if user_input := st.chat_input("PDF 문서에 대해 질문해보세요..."):
    st.chat_message("user").write(f"{user_input}")
    st.session_state["messages"].append(ChatMessage(role="user", content=user_input))
    
    # 답변 생성
    with st.chat_message("assistant"):
        if st.session_state["pdf_chatbot"] is None:
            st.error("❌ 시스템이 초기화되지 않았습니다. 사이드바에서 '시스템 초기화' 버튼을 눌러주세요.")
        else:
            with st.spinner("🔍 관련 문서를 검색하고 답변을 생성하는 중..."):
                answer = st.session_state["pdf_chatbot"].ask_question(user_input)
                st.write(answer)
                st.session_state["messages"].append(
                    ChatMessage(role="assistant", content=answer)
                )

# 푸터
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        📄 PDF 문서 Q&A | Powered by Solar LLM
    </div>
    """, 
    unsafe_allow_html=True
)
