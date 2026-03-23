import uuid
import chromadb
import requests
 
from bs4 import BeautifulSoup
from pypdf import PdfReader
from io import BytesIO
from urllib.parse import urlparse
from fastapi import UploadFile
from typing import Optional
 
from utils.helper import chunk_text
from src.model_config.llm_config import OpenAIService
 
import os
from dotenv import load_dotenv
load_dotenv()
 
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
 
client = chromadb.PersistentClient(path="chroma_db")
openai_service = OpenAIService(api_key=OPENAI_API_KEY)
embedding_fn = openai_service.get_embedding_function()
 
 
def read_txt(file: UploadFile):

    file.file.seek(0)
    content = file.file.read().decode("utf-8")
    return [(1, content)]
 
 
def fetch_url_content(url: str):
    headers = {"User-Agent": "RAGBot"}
    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()
 
    content_type = response.headers.get("content-type", "").lower()
 
    if "pdf" in content_type or url.lower().endswith(".pdf"):
        reader = PdfReader(BytesIO(response.content))
        pages = []
        for page_no, page in enumerate(reader.pages):
            txt = page.extract_text()
            if txt:
                pages.append((page_no + 1, txt))
        return "pdf", pages
 
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
 
    text = soup.get_text(separator="\n")
    clean_text = "\n".join(
        line.strip() for line in text.splitlines() if line.strip()
    )
    return "url", [(1, clean_text)]
 
 
def read_pdf(file: UploadFile) :
    reader = PdfReader(file.file)
    pages = []
    for page_no, page in enumerate(reader.pages):
        txt = page.extract_text()
        if txt:
            pages.append((page_no + 1, txt))
    return pages
 
 
async def upload_knowledge(
    url: Optional[str] = None,
    file: Optional[UploadFile] = None,
):
 
    if url:
        source_type, pages = fetch_url_content(url)
        document_name = url
 
    elif file is not None:
        filename = file.filename.lower()
 
        if filename.endswith(".pdf"):
            source_type = "pdf"
            document_name = file.filename
            pages = read_pdf(file)
 
        elif filename.endswith(".txt"):
            source_type = "text"
            document_name = file.filename
            pages = read_txt(file=file)
 
        else:
            raise ValueError(
                f"Unsupported file type: '{file.filename}'. "
                "Accepted types: .pdf, .txt"
            )
 
    else:
        raise ValueError("Provide a file (.pdf / .txt) or a URL.")
 
    if not pages:
        raise ValueError("No text could be extracted from the provided source.")
 

    bot_id = str(uuid.uuid4())
 
    collection = client.get_or_create_collection(
        name=f"bot_{bot_id}",
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"},
    )
 
    all_chunks: list[str] = []
    all_metadatas: list[dict] = []
    ids: list[str] = []
 
    for page_no, page_text in pages:
        chunks = chunk_text(page_text)
        current_section = "General"
 
        for i, chunk in enumerate(chunks):
            first_line = chunk.split("\n")[0]
            if first_line.isupper() and len(first_line) < 80:
                current_section = first_line
 
            ids.append(f"{bot_id}_p{page_no}_c{i}")
            all_chunks.append(chunk)
            all_metadatas.append({
                "bot_id":        bot_id,
                "page_number":   page_no,
                "chunk_index":   i,
                "chunk_size":    len(chunk),
                "section":       current_section,
                "source_type":   source_type,
                "document_name": document_name,
                "domain":        urlparse(url).netloc if url else "",
            })
 
    collection.add(
        documents=all_chunks,
        ids=ids,
        metadatas=all_metadatas,
    )
 
    return bot_id
 