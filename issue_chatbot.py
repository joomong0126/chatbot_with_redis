"""
회사 내부 문서 기반 이슈/해결안 Q&A 챗봇
벡터 검색과 Solar LLM을 활용한 질문-답변 시스템
"""

import os
from typing import List, Dict, Any, Optional
from langchain_upstage import ChatUpstage
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

from embedding_service import UpstageEmbeddingService
from vector_database import VectorDatabase

load_dotenv()

class IssueChatbot:
    """회사 내부 문서 기반 이슈/해결안 Q&A 챗봇"""
    
    def __init__(self, collection_name: str = "company_documents"):
        """
        IssueChatbot 초기화
        
        Args:
            collection_name (str): 벡터DB 컬렉션 이름
        """
        self.embedding_service = UpstageEmbeddingService()
        self.vector_db = VectorDatabase(collection_name=collection_name)
        
        # Solar LLM 초기화
        api_key = os.getenv("UPSTAGE_API_KEY")
        self.llm = ChatUpstage(
            model='solar-mini',
            api_key=api_key,
            temperature=0.1  # 일관된 답변을 위해 낮은 temperature 설정
        )
        
        # 시스템 프롬프트 설정
        self.system_prompt = """
당신은 회사 내부 문서를 기반으로 이슈와 해결안에 대해 답변하는 전문 챗봇입니다.

다음 규칙을 따라 답변해주세요:
1. 제공된 참고 자료를 기반으로 정확하고 구체적인 답변을 제공하세요.
2. 이슈와 해결안을 명확히 구분하여 설명하세요.
3. 답변에 출처 문서 정보를 포함하세요.
4. 참고 자료에 없는 내용은 추측하지 말고 "참고 자료에 해당 정보가 없습니다"라고 답변하세요.
5. 답변은 한국어로 작성하세요.
6. 답변 마지막에 "🍀"를 붙여주세요.

참고 자료:
{context}

질문: {question}
"""
    
    def ask_question(self, question: str, n_results: int = 5) -> str:
        """
        질문에 대한 답변을 생성합니다.
        
        Args:
            question (str): 사용자 질문
            n_results (int): 검색할 관련 문서 수
            
        Returns:
            str: 생성된 답변
        """
        try:
            print(f"🤔 질문 처리 중: {question}")
            
            # 1. 질문을 임베딩으로 변환
            query_embedding = self.embedding_service.create_embedding(question)
            if not query_embedding:
                return "❌ 질문 처리 중 오류가 발생했습니다. 다시 시도해주세요. 🍀"
            
            # 2. 벡터DB에서 유사한 문서 검색
            search_results = self.vector_db.search_similar_documents(
                query_embedding=query_embedding,
                n_results=n_results
            )
            
            if not search_results or 'documents' not in search_results:
                return "❌ 관련 문서를 찾을 수 없습니다. 다른 질문을 시도해보세요. 🍀"
            
            # 3. 검색된 문서들을 컨텍스트로 구성
            context_docs = search_results['documents'][0]
            metadatas = search_results['metadatas'][0] if 'metadatas' in search_results else []
            
            context_text = ""
            for i, (doc, metadata) in enumerate(zip(context_docs, metadatas)):
                file_name = metadata.get('file_name', 'Unknown') if metadata else f'Document_{i+1}'
                context_text += f"[출처: {file_name}]\n{doc}\n\n"
            
            # 4. 프롬프트 구성
            prompt = self.system_prompt.format(
                context=context_text,
                question=question
            )
            
            # 5. LLM으로 답변 생성
            messages = [
                SystemMessage(content="당신은 회사 내부 문서 기반 이슈/해결안 전문 챗봇입니다."),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            answer = response.content
            
            print(f"✅ 답변 생성 완료")
            return answer
            
        except Exception as e:
            print(f"❌ 답변 생성 중 오류 발생: {e}")
            return f"❌ 답변 생성 중 오류가 발생했습니다: {str(e)} 🍀"
    
    def get_related_issues(self, topic: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """
        특정 주제와 관련된 이슈들을 검색합니다.
        
        Args:
            topic (str): 검색할 주제
            n_results (int): 반환할 결과 수
            
        Returns:
            List[Dict[str, Any]]: 관련 이슈 리스트
        """
        try:
            # 주제를 임베딩으로 변환
            topic_embedding = self.embedding_service.create_embedding(topic)
            if not topic_embedding:
                return []
            
            # 벡터DB에서 유사한 문서 검색
            search_results = self.vector_db.search_similar_documents(
                query_embedding=topic_embedding,
                n_results=n_results
            )
            
            if not search_results or 'documents' not in search_results:
                return []
            
            # 결과 정리
            related_issues = []
            documents = search_results['documents'][0]
            metadatas = search_results['metadatas'][0] if 'metadatas' in search_results else []
            distances = search_results['distances'][0] if 'distances' in search_results else []
            
            for i, (doc, metadata, distance) in enumerate(zip(documents, metadatas, distances)):
                related_issues.append({
                    'content': doc,
                    'file_name': metadata.get('file_name', 'Unknown') if metadata else f'Document_{i+1}',
                    'similarity_score': 1 - distance,  # 거리를 유사도로 변환
                    'rank': i + 1
                })
            
            return related_issues
            
        except Exception as e:
            print(f"❌ 관련 이슈 검색 중 오류 발생: {e}")
            return []
    
    def get_database_stats(self) -> Dict[str, Any]:
        """
        데이터베이스 통계 정보를 반환합니다.
        
        Returns:
            Dict[str, Any]: 데이터베이스 통계
        """
        return self.vector_db.get_collection_info()
    
    def reset_database(self) -> bool:
        """
        데이터베이스를 초기화합니다.
        
        Returns:
            bool: 성공 여부
        """
        return self.vector_db.reset_collection()

# 사용 예시
if __name__ == "__main__":
    # 챗봇 초기화
    chatbot = IssueChatbot()
    
    # 데이터베이스 통계 확인
    stats = chatbot.get_database_stats()
    print(f"📊 데이터베이스 통계: {stats}")
    
    # 테스트 질문들
    test_questions = [
        "시스템 장애 발생 시 대응 절차는 무엇인가요?",
        "데이터베이스 연결 오류는 어떻게 해결하나요?",
        "사용자 인증 문제 해결 방법을 알려주세요."
    ]
    
    # 질문-답변 테스트
    for question in test_questions:
        print(f"\n🤔 질문: {question}")
        answer = chatbot.ask_question(question)
        print(f"💬 답변: {answer}")
        print("-" * 80)
    
    # 관련 이슈 검색 테스트
    print(f"\n🔍 '시스템 장애' 관련 이슈 검색:")
    related_issues = chatbot.get_related_issues("시스템 장애", n_results=3)
    for issue in related_issues:
        print(f"  {issue['rank']}. [{issue['file_name']}] {issue['content'][:100]}...")
        print(f"     유사도: {issue['similarity_score']:.3f}")
