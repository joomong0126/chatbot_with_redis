"""
Chroma 벡터DB 저장 및 검색 모듈
회사 내부 문서 기반 이슈/해결안 Q&A 챗봇을 위한 벡터 데이터베이스 관리
"""

import os
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import uuid

class VectorDatabase:
    """Chroma 벡터DB 관리 클래스"""
    
    def __init__(self, collection_name: str = "company_documents", persist_directory: str = "./chroma_db"):
        """
        VectorDatabase 초기화
        
        Args:
            collection_name (str): 컬렉션 이름
            persist_directory (str): 데이터베이스 저장 디렉토리
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        
        # ChromaDB 클라이언트 초기화
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # 컬렉션 가져오기 또는 생성
        try:
            self.collection = self.client.get_collection(name=collection_name)
            print(f"✅ 기존 컬렉션 로드: {collection_name}")
        except:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "회사 내부 문서 기반 이슈/해결안 Q&A"}
            )
            print(f"🆕 새 컬렉션 생성: {collection_name}")
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> bool:
        """
        문서들을 벡터DB에 추가합니다.
        
        Args:
            documents (List[Dict[str, Any]]): 문서 리스트
                각 문서는 {'file_name', 'paragraph_id', 'content', 'embedding'} 키를 가져야 함
                
        Returns:
            bool: 성공 여부
        """
        try:
            # 데이터 준비
            ids = []
            embeddings = []
            documents_text = []
            metadatas = []
            
            for doc in documents:
                if 'embedding' in doc and doc['embedding']:
                    ids.append(doc['paragraph_id'])
                    embeddings.append(doc['embedding'])
                    documents_text.append(doc['content'])
                    metadatas.append({
                        'file_name': doc['file_name'],
                        'paragraph_id': doc['paragraph_id']
                    })
            
            if not ids:
                print("❌ 추가할 유효한 문서가 없습니다.")
                return False
            
            # 벡터DB에 추가
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=documents_text,
                metadatas=metadatas
            )
            
            print(f"✅ {len(ids)}개 문서를 벡터DB에 추가했습니다.")
            return True
            
        except Exception as e:
            print(f"❌ 문서 추가 중 오류 발생: {e}")
            return False
    
    def search_similar_documents(self, query_embedding: List[float], n_results: int = 5) -> Dict[str, Any]:
        """
        유사한 문서를 검색합니다.
        
        Args:
            query_embedding (List[float]): 검색 쿼리의 임베딩 벡터
            n_results (int): 반환할 결과 수
            
        Returns:
            Dict[str, Any]: 검색 결과
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            print(f"🔍 {n_results}개 유사 문서 검색 완료")
            return results
            
        except Exception as e:
            print(f"❌ 문서 검색 중 오류 발생: {e}")
            return {}
    
    def get_collection_info(self) -> Dict[str, Any]:
        """
        컬렉션 정보를 반환합니다.
        
        Returns:
            Dict[str, Any]: 컬렉션 정보
        """
        try:
            count = self.collection.count()
            return {
                'collection_name': self.collection_name,
                'document_count': count,
                'persist_directory': self.persist_directory
            }
        except Exception as e:
            print(f"❌ 컬렉션 정보 조회 중 오류 발생: {e}")
            return {}
    
    def reset_collection(self) -> bool:
        """
        컬렉션을 초기화합니다.
        
        Returns:
            bool: 성공 여부
        """
        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "회사 내부 문서 기반 이슈/해결안 Q&A"}
            )
            print(f"🔄 컬렉션 초기화 완료: {self.collection_name}")
            return True
        except Exception as e:
            print(f"❌ 컬렉션 초기화 중 오류 발생: {e}")
            return False
    
    def delete_documents_by_file(self, file_name: str) -> bool:
        """
        특정 파일의 모든 문서를 삭제합니다.
        
        Args:
            file_name (str): 삭제할 파일명
            
        Returns:
            bool: 성공 여부
        """
        try:
            # 해당 파일의 모든 문서 ID 조회
            results = self.collection.get(
                where={"file_name": file_name},
                include=['metadatas']
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                print(f"✅ {file_name}의 {len(results['ids'])}개 문서 삭제 완료")
                return True
            else:
                print(f"⚠️ {file_name}에 해당하는 문서가 없습니다.")
                return False
                
        except Exception as e:
            print(f"❌ 문서 삭제 중 오류 발생: {e}")
            return False

# 사용 예시
if __name__ == "__main__":
    # 벡터DB 초기화
    vector_db = VectorDatabase()
    
    # 컬렉션 정보 출력
    info = vector_db.get_collection_info()
    print(f"📊 컬렉션 정보: {info}")
    
    # 테스트 문서 추가
    test_documents = [
        {
            'file_name': 'test.pdf',
            'paragraph_id': 'test_para0',
            'content': '시스템 장애 발생 시 대응 절차를 설명합니다.',
            'embedding': [0.1, 0.2, 0.3] * 100  # 테스트용 임베딩 (실제로는 768차원)
        }
    ]
    
    # 문서 추가
    success = vector_db.add_documents(test_documents)
    if success:
        print("✅ 테스트 문서 추가 성공")
        
        # 검색 테스트
        query_embedding = [0.1, 0.2, 0.3] * 100
        results = vector_db.search_similar_documents(query_embedding, n_results=3)
        
        if results and 'documents' in results:
            print(f"🔍 검색 결과: {len(results['documents'][0])}개 문서")
            for i, doc in enumerate(results['documents'][0]):
                print(f"  {i+1}. {doc[:100]}...")
