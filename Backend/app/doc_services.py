from langchain_text_splitters import RecursiveCharacterTextSplitter
from io import BytesIO
from pypdf import PdfReader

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


def doc_main():

    document = r"C:\Users\Srujan Bali\Documents\Srujan\Programming\WebDev\DocGossip\Backend\app\temp_pdf_files\Professional Ethics.pdf"

    with open(document, "rb") as f:
        file_bytes = f.read()

    extracted_text = extract_text_from_pdf(file_bytes=file_bytes)
    splitted_text = chunk_document_text(extracted_text)

    with open(r"C:\Users\Srujan Bali\Documents\Srujan\Programming\WebDev\DocGossip\Backend\app\temp_pdf_files\splitted_text.txt", "w", encoding="utf-8") as  f:
        for idx, chunk in enumerate(splitted_text, start=1):
            f.write(f"--- CHUNK {idx} (len={len(chunk)}) ---\n")
            f.write(chunk)
            f.write("\n\n")

if __name__ == "__main__":
    doc_main()