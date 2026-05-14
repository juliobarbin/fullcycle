import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector

load_dotenv()

PDF_PATH = os.getenv("PDF_PATH", "document.pdf")
DATABASE_URL = os.environ["DATABASE_URL"]
COLLECTION = os.getenv("PG_COLLECTION_NAME", "documents_gemini")
EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "models/embedding-001")


def main():
    pdf = Path(PDF_PATH)
    if not pdf.exists():
        raise SystemExit(f"PDF nao encontrado: {pdf.resolve()}")

    docs = PyPDFLoader(str(pdf)).load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, chunk_overlap=150, add_start_index=False
    )
    chunks = splitter.split_documents(docs)
    if not chunks:
        raise SystemExit("Nenhum chunk gerado.")

    for c in chunks:
        c.metadata = {k: v for k, v in c.metadata.items() if v not in ("", None)}

    import time
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBED_MODEL)
    store = PGVector(
        embeddings=embeddings,
        collection_name=COLLECTION,
        connection=DATABASE_URL,
        use_jsonb=True,
    )
    batch = 5
    total = len(chunks)
    for i in range(0, total, batch):
        sub = chunks[i:i+batch]
        ids = [f"doc-{i+j}" for j in range(len(sub))]
        for attempt in range(6):
            try:
                store.add_documents(documents=sub, ids=ids)
                break
            except Exception as e:
                wait = 15 * (attempt + 1)
                print(f"[batch {i}-{i+len(sub)}] erro: {type(e).__name__}; retry em {wait}s")
                time.sleep(wait)
        else:
            raise SystemExit("Falhou apos retries.")
        print(f"  {min(i+batch,total)}/{total}")
        time.sleep(4)
    print(f"Ingestao OK: {total} chunks -> collection '{COLLECTION}'.")


if __name__ == "__main__":
    main()
