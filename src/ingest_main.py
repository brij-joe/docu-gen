import logging

from dotenv import load_dotenv

from src.services.doc_store_service import DocStoreService
from src.services.vector_store_service import VectorStoreServices


# Application Constants
DOC_STORE_ROOT = "c:/temp/documents"
VECTOR_STORE_ROOT = "c:/temp/vector_store/faiss_index.bin"
TASK_TYPE = "SEMANTIC_SIMILARITY"

# load environment variables
load_dotenv("C:/temp/.env", verbose=True)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    # Initialize document service and ingest a document
    doc_service = DocStoreService(base_folder=DOC_STORE_ROOT)
    ingested_path = doc_service.ingest_from_path("C:\\Users\\brij_\\Desktop\\resumes\\Profile_Brijesh.pdf")
    logger.info(f"Document ingested to: {ingested_path}")
    text_content = doc_service.parse_document()
    chunks = doc_service.chunk_text(text_content, 512, 16)
    embeddings = doc_service.embed_texts(chunks, task_type=TASK_TYPE)
    logger.info(f"Generated {len(embeddings)} embeddings for document chunks.")

    # Store embeddings in vector store
    vector_store = VectorStoreServices(vector_store_root=VECTOR_STORE_ROOT)
    metadata = [{"chunk": chunk, "document": str(ingested_path)} for chunk in chunks]
    logger.info(f"Adding {len(embeddings)} embeddings with metadata...")
    vector_store.add_embeddings(embeddings, metadata)
    logger.info(f"Stored {len(embeddings)} embeddings in the vector store.")

if __name__ == "__main__":
  main()
