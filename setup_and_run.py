"""
회사 내부 문서 기반 이슈/해결안 Q&A 챗봇 설정 및 실행 스크립트
전체 워크플로우를 테스트하고 실행할 수 있는 통합 스크립트
"""

import os
import sys
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

def check_environment():
    """환경 설정 확인"""
    print("🔍 환경 설정 확인 중...")
    
    required_vars = [
        "UPSTAGE_API_KEY",
        "GCS_BUCKET_NAME"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ 다음 환경 변수가 설정되지 않았습니다: {', '.join(missing_vars)}")
        print("📝 env_template.txt 파일을 참고하여 .env 파일을 설정해주세요.")
        return False
    
    print("✅ 환경 설정 확인 완료!")
    return True

def test_pdf_processing():
    """PDF 처리 기능 테스트"""
    print("\n📄 PDF 처리 기능 테스트...")
    
    try:
        from pdf_processor import PDFProcessor
        
        processor = PDFProcessor()
        pdf_files = processor.list_pdf_files()
        
        if pdf_files:
            print(f"✅ {len(pdf_files)}개의 PDF 파일을 발견했습니다.")
            for file in pdf_files[:3]:  # 처음 3개만 표시
                print(f"  - {file}")
            if len(pdf_files) > 3:
                print(f"  ... 및 {len(pdf_files) - 3}개 더")
        else:
            print("⚠️ PDF 파일이 없습니다. GCS 버킷에 PDF 파일을 업로드해주세요.")
        
        return True
        
    except Exception as e:
        print(f"❌ PDF 처리 테스트 실패: {e}")
        return False

def test_embedding_service():
    """임베딩 서비스 테스트"""
    print("\n🧠 임베딩 서비스 테스트...")
    
    try:
        from embedding_service import UpstageEmbeddingService
        
        service = UpstageEmbeddingService()
        test_text = "시스템 장애 발생 시 대응 절차"
        
        embedding = service.create_embedding(test_text)
        
        if embedding:
            print(f"✅ 임베딩 생성 성공: {len(embedding)}차원")
            return True
        else:
            print("❌ 임베딩 생성 실패")
            return False
            
    except Exception as e:
        print(f"❌ 임베딩 서비스 테스트 실패: {e}")
        return False

def test_vector_database():
    """벡터 데이터베이스 테스트"""
    print("\n🗄️ 벡터 데이터베이스 테스트...")
    
    try:
        from vector_database import VectorDatabase
        
        vector_db = VectorDatabase(collection_name="test_collection")
        info = vector_db.get_collection_info()
        
        print(f"✅ 벡터DB 연결 성공: {info}")
        return True
        
    except Exception as e:
        print(f"❌ 벡터 데이터베이스 테스트 실패: {e}")
        return False

def test_chatbot():
    """챗봇 테스트"""
    print("\n🤖 챗봇 테스트...")
    
    try:
        from issue_chatbot import IssueChatbot
        
        chatbot = IssueChatbot(collection_name="test_collection")
        stats = chatbot.get_database_stats()
        
        print(f"✅ 챗봇 초기화 성공: {stats}")
        return True
        
    except Exception as e:
        print(f"❌ 챗봇 테스트 실패: {e}")
        return False

def run_full_workflow():
    """전체 워크플로우 실행"""
    print("\n🚀 전체 워크플로우 실행...")
    
    try:
        from pdf_processor import PDFProcessor, split_text_into_paragraphs
        from embedding_service import UpstageEmbeddingService
        from vector_database import VectorDatabase
        from issue_chatbot import IssueChatbot
        
        # 1. PDF 처리
        print("1️⃣ PDF 문서 처리 중...")
        processor = PDFProcessor()
        documents = processor.process_all_pdfs()
        
        if not documents:
            print("⚠️ 처리할 PDF 파일이 없습니다.")
            return False
        
        # 2. 문단 분할
        print("2️⃣ 문단 분할 중...")
        all_paragraphs = []
        for file_name, text in documents.items():
            paragraphs = split_text_into_paragraphs(text)
            for idx, para in enumerate(paragraphs):
                all_paragraphs.append({
                    'file_name': file_name,
                    'paragraph_id': f"{file_name}_para{idx}",
                    'content': para
                })
        
        print(f"✅ {len(all_paragraphs)}개 문단 생성")
        
        # 3. 임베딩 생성
        print("3️⃣ 임베딩 생성 중...")
        embedding_service = UpstageEmbeddingService()
        paragraphs_with_embeddings = embedding_service.create_embeddings_for_paragraphs(all_paragraphs)
        
        print(f"✅ {len(paragraphs_with_embeddings)}개 임베딩 생성")
        
        # 4. 벡터DB 저장
        print("4️⃣ 벡터DB 저장 중...")
        vector_db = VectorDatabase()
        success = vector_db.add_documents(paragraphs_with_embeddings)
        
        if not success:
            print("❌ 벡터DB 저장 실패")
            return False
        
        print("✅ 벡터DB 저장 완료")
        
        # 5. 챗봇 테스트
        print("5️⃣ 챗봇 테스트 중...")
        chatbot = IssueChatbot()
        
        test_questions = [
            "시스템 장애 발생 시 대응 절차는 무엇인가요?",
            "데이터베이스 연결 오류는 어떻게 해결하나요?"
        ]
        
        for question in test_questions:
            print(f"\n🤔 질문: {question}")
            answer = chatbot.ask_question(question)
            print(f"💬 답변: {answer[:200]}...")
        
        print("\n🎉 전체 워크플로우 실행 완료!")
        return True
        
    except Exception as e:
        print(f"❌ 전체 워크플로우 실행 실패: {e}")
        return False

def main():
    """메인 함수"""
    print("📚 회사 내부 문서 기반 이슈/해결안 Q&A 챗봇")
    print("=" * 60)
    
    # 환경 설정 확인
    if not check_environment():
        return
    
    # 개별 기능 테스트
    tests = [
        ("PDF 처리", test_pdf_processing),
        ("임베딩 서비스", test_embedding_service),
        ("벡터 데이터베이스", test_vector_database),
        ("챗봇", test_chatbot)
    ]
    
    all_passed = True
    for test_name, test_func in tests:
        if not test_func():
            all_passed = False
    
    if not all_passed:
        print("\n❌ 일부 테스트가 실패했습니다. 설정을 확인해주세요.")
        return
    
    print("\n✅ 모든 테스트 통과!")
    
    # 전체 워크플로우 실행 여부 확인
    print("\n" + "=" * 60)
    choice = input("전체 워크플로우를 실행하시겠습니까? (y/n): ").lower()
    
    if choice == 'y':
        run_full_workflow()
    else:
        print("👋 테스트 완료! Streamlit 앱을 실행하려면 다음 명령어를 사용하세요:")
        print("streamlit run app_pdf_chatbot.py")

if __name__ == "__main__":
    main()
