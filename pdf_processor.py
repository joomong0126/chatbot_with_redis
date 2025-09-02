"""
PDF 처리 및 GCS 연동 모듈
회사 내부 문서 기반 이슈/해결안 Q&A 챗봇을 위한 PDF 텍스트 추출 기능
"""

import io
import os
from typing import List, Dict, Any
from google.cloud import storage
import PyPDF2
from dotenv import load_dotenv

load_dotenv()

class PDFProcessor:
    """PDF 파일 처리 및 GCS 연동 클래스"""
    
    def __init__(self, bucket_name: str = None, service_account_path: str = None):
        """
        PDFProcessor 초기화
        
        Args:
            bucket_name (str): GCS 버킷 이름
            service_account_path (str): 서비스 계정 JSON 파일 경로
        """
        self.bucket_name = bucket_name or os.getenv("GCS_BUCKET_NAME", "your-bucket-name")
        
        # 서비스 계정 JSON 파일 경로 설정
        if service_account_path:
            self.service_account_path = service_account_path
        else:
            # 환경변수에서 서비스 계정 파일 경로 가져오기
            self.service_account_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        
        # GCS 클라이언트 초기화
        if self.service_account_path:
            self.client = storage.Client.from_service_account_json(self.service_account_path)
            print(f"✅ 서비스 계정으로 GCS 클라이언트 초기화: {self.service_account_path}")
        else:
            self.client = storage.Client()
            print("⚠️ 기본 인증으로 GCS 클라이언트 초기화")
        
        self.bucket = self.client.bucket(self.bucket_name)
    
    def list_pdf_files(self) -> List[str]:
        """
        GCS 버킷에서 PDF 파일 목록을 가져옵니다.
        
        Returns:
            List[str]: PDF 파일명 리스트
        """
        try:
            blobs = self.bucket.list_blobs(prefix="")
            pdf_files = [blob.name for blob in blobs if blob.name.lower().endswith('.pdf')]
            print(f"📁 GCS에서 {len(pdf_files)}개의 PDF 파일을 발견했습니다.")
            return pdf_files
        except Exception as e:
            print(f"❌ PDF 파일 목록 조회 중 오류 발생: {e}")
            return []
    
    def load_pdf_from_gcs(self, file_name: str) -> bytes:
        """
        GCS에서 PDF 파일을 메모리로 로드합니다.
        
        Args:
            file_name (str): PDF 파일명
            
        Returns:
            bytes: PDF 파일의 바이트 데이터
        """
        try:
            blob = self.bucket.blob(file_name)
            pdf_bytes = blob.download_as_bytes()
            print(f"✅ PDF 파일 로드 완료: {file_name}")
            return pdf_bytes
        except Exception as e:
            print(f"❌ PDF 파일 로드 실패 ({file_name}): {e}")
            return None
    
    def extract_text_from_pdf(self, pdf_bytes: bytes) -> str:
        """
        PDF 바이트 데이터에서 텍스트를 추출합니다.
        
        Args:
            pdf_bytes (bytes): PDF 파일의 바이트 데이터
            
        Returns:
            str: 추출된 텍스트
        """
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            text = ""
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text() + "\n"
            
            print(f"✅ 텍스트 추출 완료: {len(text)} 문자")
            return text
        except Exception as e:
            print(f"❌ 텍스트 추출 실패: {e}")
            return ""
    
    def process_all_pdfs(self) -> Dict[str, str]:
        """
        GCS 버킷의 모든 PDF 파일을 처리하여 텍스트를 추출합니다.
        
        Returns:
            Dict[str, str]: 파일명을 키로 하고 추출된 텍스트를 값으로 하는 딕셔너리
        """
        pdf_files = self.list_pdf_files()
        processed_docs = {}
        
        for file_name in pdf_files:
            print(f"🔄 처리 중: {file_name}")
            
            # PDF 로드
            pdf_bytes = self.load_pdf_from_gcs(file_name)
            if pdf_bytes is None:
                continue
            
            # 텍스트 추출
            text = self.extract_text_from_pdf(pdf_bytes)
            if text.strip():
                processed_docs[file_name] = text
                print(f"✅ 처리 완료: {file_name}")
            else:
                print(f"⚠️ 텍스트가 비어있음: {file_name}")
        
        print(f"🎉 총 {len(processed_docs)}개 파일 처리 완료")
        return processed_docs

def split_text_into_paragraphs(text: str) -> List[str]:
    """
    텍스트를 문단 단위로 분할합니다.
    회사 내부 문서의 이슈/해결안 단위로 나누기 위해 \\n\\n 기준으로 분할
    
    Args:
        text (str): 분할할 텍스트
        
    Returns:
        List[str]: 문단 리스트
    """
    # 빈 줄(\n\n) 기준으로 문단 분할
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    
    # 너무 짧은 문단은 제거 (10자 미만)
    filtered_paragraphs = [p for p in paragraphs if len(p) >= 10]
    
    print(f"📝 문단 분할 완료: {len(filtered_paragraphs)}개 문단")
    return filtered_paragraphs

# 사용 예시
if __name__ == "__main__":
    # PDF 처리기 초기화
    processor = PDFProcessor()
    
    # 모든 PDF 파일 처리
    documents = processor.process_all_pdfs()
    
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
    
    print(f"📊 총 {len(all_paragraphs)}개 문단 생성 완료")
