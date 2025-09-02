"""
Upstage API를 이용한 임베딩 생성 서비스
회사 내부 문서 기반 이슈/해결안 Q&A 챗봇을 위한 벡터화 기능
"""

import os
import hashlib
import random
from typing import List, Dict, Any
from dotenv import load_dotenv
from langchain_upstage import UpstageEmbeddings

load_dotenv()

class UpstageEmbeddingService:
    """Upstage API를 이용한 임베딩 생성 서비스"""
    
    def __init__(self, model_name: str = "solar-embedding-1-large"):
        """UpstageEmbeddingService 초기화"""
        self.model_name = model_name
        self.api_key = os.getenv("UPSTAGE_API_KEY")
        
        # LangChain UpstageEmbeddings 초기화
        if self.api_key and self.api_key != "test_key":
            try:
                self.embeddings = UpstageEmbeddings(model=self.model_name)
                print(f"✅ Upstage 임베딩 모델 초기화 완료: {self.model_name}")
            except Exception as e:
                print(f"❌ Upstage 임베딩 모델 초기화 실패: {e}")
                self.embeddings = None
        else:
            print("⚠️ 테스트 모드: 더미 임베딩 사용")
            self.embeddings = None
        
        print(f"🔑 API Key: {self.api_key[:15]}..." if self.api_key else "❌ API Key not found")
    

    
    def create_embedding(self, text: str) -> List[float]:
        """
        단일 텍스트에 대한 임베딩을 생성합니다.
        
        Args:
            text (str): 임베딩을 생성할 텍스트
            
        Returns:
            List[float]: 임베딩 벡터
        """
        # LangChain UpstageEmbeddings가 없는 경우 더미 임베딩 생성
        if self.embeddings is None:
            print("⚠️ 테스트 모드: 더미 임베딩 생성")
            
            # 텍스트를 기반으로 일관된 더미 임베딩 생성
            text_hash = hashlib.md5(text.encode()).hexdigest()
            random.seed(int(text_hash[:8], 16))
            
            # 768차원 더미 임베딩 생성 (Solar 임베딩 모델 크기)
            dummy_embedding = [random.uniform(-1, 1) for _ in range(768)]
            print(f"✅ 더미 임베딩 생성 완료: {len(dummy_embedding)}차원")
            return dummy_embedding
        
        try:
            # LangChain UpstageEmbeddings 사용
            embedding = self.embeddings.embed_query(text)
            print(f"✅ Upstage Solar 임베딩 생성 완료: {len(embedding)}차원")
            return embedding
                
        except Exception as e:
            print(f"❌ 임베딩 생성 중 오류 발생: {e}")
            # 오류 시 더미 임베딩 반환
            text_hash = hashlib.md5(text.encode()).hexdigest()
            random.seed(int(text_hash[:8], 16))
            dummy_embedding = [random.uniform(-1, 1) for _ in range(768)]
            print(f"⚠️ 더미 임베딩으로 대체: {len(dummy_embedding)}차원")
            return dummy_embedding
    
    def create_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        여러 텍스트에 대한 임베딩을 배치로 생성합니다.
        
        Args:
            texts (List[str]): 임베딩을 생성할 텍스트 리스트
            
        Returns:
            List[List[float]]: 임베딩 벡터 리스트
        """
        # LangChain UpstageEmbeddings가 없는 경우 더미 임베딩 생성
        if self.embeddings is None:
            print("⚠️ 테스트 모드: 더미 임베딩 배치 생성")
            embeddings = []
            for i, text in enumerate(texts):
                print(f"🔄 더미 임베딩 생성 중 ({i+1}/{len(texts)})")
                embedding = self.create_embedding(text)
                embeddings.append(embedding)
            return embeddings
        
        try:
            # LangChain UpstageEmbeddings 배치 처리 사용
            print(f"🔄 Upstage Solar 배치 임베딩 생성 중: {len(texts)}개")
            embeddings = self.embeddings.embed_documents(texts)
            print(f"✅ Upstage Solar 배치 임베딩 생성 완료: {len(embeddings)}개")
            return embeddings
        except Exception as e:
            print(f"❌ 배치 임베딩 생성 중 오류 발생: {e}")
            # 오류 시 개별 처리로 대체
            embeddings = []
            for i, text in enumerate(texts):
                print(f"🔄 개별 임베딩 생성 중 ({i+1}/{len(texts)})")
                embedding = self.create_embedding(text)
                embeddings.append(embedding)
            return embeddings
    
    def create_embeddings_for_paragraphs(self, paragraphs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        문단 리스트에 대한 임베딩을 생성합니다.
        
        Args:
            paragraphs (List[Dict[str, Any]]): 문단 정보 리스트
                각 문단은 {'file_name', 'paragraph_id', 'content'} 키를 가져야 함
                
        Returns:
            List[Dict[str, Any]]: 임베딩이 추가된 문단 정보 리스트
        """
        print(f"🚀 {len(paragraphs)}개 문단에 대한 임베딩 생성 시작")
        
        # 텍스트만 추출
        texts = [para['content'] for para in paragraphs]
        
        # 배치 임베딩 생성
        embeddings = self.create_embeddings_batch(texts)
        
        # 결과 결합
        result = []
        for i, (para, embedding) in enumerate(zip(paragraphs, embeddings)):
            if embedding:  # 임베딩이 성공적으로 생성된 경우만
                para_with_embedding = para.copy()
                para_with_embedding['embedding'] = embedding
                result.append(para_with_embedding)
            else:
                print(f"⚠️ 임베딩 생성 실패로 제외: {para['paragraph_id']}")
        
        print(f"✅ 임베딩 생성 완료: {len(result)}개 문단")
        return result

# 사용 예시
if __name__ == "__main__":
    # 임베딩 서비스 초기화
    embedding_service = SolarEmbeddingService()
    
    # 테스트 텍스트
    test_texts = [
        "시스템 장애 발생 시 대응 절차",
        "데이터베이스 연결 오류 해결 방법",
        "사용자 인증 문제 해결 가이드"
    ]
    
    # 임베딩 생성 테스트
    for text in test_texts:
        embedding = embedding_service.create_embedding(text)
        if embedding:
            print(f"텍스트: {text[:50]}...")
            print(f"임베딩 차원: {len(embedding)}")
            print(f"임베딩 샘플: {embedding[:5]}...")
            print("-" * 50)
