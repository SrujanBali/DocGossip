from langchain_text_splitters import RecursiveCharacterTextSplitter
from io import BytesIO
from pypdf import PdfReader
from app.models import DocumentChunk, db

def make_response(success: bool, message: str, **kwargs) -> dict:
    response = {
        "success": success,
        "message": message
    }
    response.update(kwargs)
    return response

def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(file_bytes))
    pages: list[str] = []

    for idx, page in enumerate(reader.pages, start=1):
        text  = (page.extract_text() or "").strip()
        if text:
            pages.append(f"[Page {idx}\n{text}]")

    return "\n\n".join(pages)

def chunk_document_text(text: str, chunk_size: int = 1800, chunk_overlap: int = 300) -> list[str]:
    cleaned = text.strip()
    if not cleaned: 
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size= chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    return splitter.split_text(cleaned)

def upload_document(file, chat_id):
    try:
        if not file or not file.filename:
            return make_response(False, "No file provided")
        if not file.filename.lower().endswith(".pdf"):
            return make_response(False, "Only pdf files are supported")

        file_bytes = file.read()
        extracted_text = extract_text_from_pdf(file_bytes)
        if not extracted_text:
            return make_response(False, "No text found in the PDF")
        
        chunks = chunk_document_text(extracted_text)
        if not chunks:
            return make_response(False, "Could not split the document into chunks")

        DocumentChunk.query.filter_by(chat_id = chat_id).delete()

        chunk_rows = [
            DocumentChunk(
                chat_id=chat_id,
                chunk_index=idx,
                text=chunk_text
            )
            for idx, chunk_text in enumerate(chunks)
        ]

        db.session.add_all(chunk_rows)
        db.session.commit()

        return make_response(True, "Successfully saved the chunks into database", chat_id= chat_id, total_chunks = len(chunk_rows))
    
    except Exception as e:
        db.session.rollback()
        return make_response(False, f"Failed to save chunks to database : {e}")