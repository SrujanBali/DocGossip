from langchain_text_splitters import RecursiveCharacterTextSplitter
from io import BytesIO
from pypdf import PdfReader
from app.models import DocumentChunk, Chat_Session ,db
from app.clients import local_client, cloud_client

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


def embed_text(texts: list[str], is_query: bool = False) -> list[list[float]]:
    prefix = "search_query: " if is_query else "search_document: "
    prefixed_inputs = [f'{prefix}{t}' for t in texts]

    response = local_client.embeddings.create(
        model="nomic-embed-text",
        input=prefixed_inputs
    )

    return [item.embedding for item in response.data]


def upload_document(file, chat_id, file_name):
    if not file_name or  file_name.strip() == "":
        return make_response(False, "Invalid filename or No filename given")
    
    BATCH_SIZE = 32
    vectors: list[list[float]] = []
    try:
        if not file or not file.filename:
            return make_response(False, "No file provided")
        if not file.filename.lower().endswith(".pdf"):
            return make_response(False, "Only pdf files are supported")

        chat = Chat_Session.query.filter_by(id=chat_id).first()
        if not chat:
            return make_response(False, "Chat not found for document upload")

        file_bytes = file.read()
        extracted_text = extract_text_from_pdf(file_bytes)
        if not extracted_text:
            return make_response(False, "No text found in the PDF")
        
        chunks = chunk_document_text(extracted_text)
        if not chunks:
            return make_response(False, "Could not split the document into chunks")

        try:
            for i in range(0, len(chunks), BATCH_SIZE):
                batch = chunks[i : i + BATCH_SIZE]
                vectors.extend(embed_text(batch, is_query=False))
        except Exception as e:
            return make_response(False, f"Error while embedding text: {e}")

        
        if len(vectors) != len(chunks):
            return make_response(False, "Vectors not equal to Chunks")

        DocumentChunk.query.filter_by(chat_id = chat_id).delete(synchronize_session=False)

        chunk_rows = [
            DocumentChunk(
                chat_id=chat_id,
                chunk_index=idx,
                text=chunk_text,
                embedding=vector
            )
            for idx, (chunk_text, vector) in enumerate(zip(chunks, vectors))
        ]

        chat.document = file_name.strip()

        db.session.add_all(chunk_rows)
        db.session.commit()


        return make_response(True, "Successfully saved the chunks into database", chat_id= chat_id, total_chunks = len(chunk_rows))
    
    except Exception as e:
        db.session.rollback()
        return make_response(False, f"Failed to save chunks to database : {e}")


def delete_document_chunks(chatID):
    chat_session = Chat_Session.query.filter_by(id = chatID).first()
    if not chat_session:
        return make_response(False, f"No chat session with the chat id {chatID} found.")
    
    document_chunks = DocumentChunk.query.filter_by(chat_id = chatID)
    if not document_chunks.first():
        return make_response(False, f"No document found for the chat id : {chatID}")
    
    try:
        deleted_count = document_chunks.delete(synchronize_session=False)
        chat_session.document = None
        db.session.commit()
        return make_response(True, "Document Deleted successfully from the database", deleted_chunks=deleted_count)
    except Exception as e:
        db.session.rollback()
        return make_response(False, f"Error occured while deleting document of chat id : {chatID}: {e}")