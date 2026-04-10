import logging
import time
import glob

from dotenv import load_dotenv

from config.app_config import TASK_TYPE, DOC_STORE_ROOT
from services.doc_store_service import DocStoreService
from services.vector_store_factory import VectorStoreFactory


# load environment variables
load_dotenv("C:/temp/.env", verbose=True)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def ingest_file(file_path: str):

    # Initialize document service and ingest a document
    doc_service = DocStoreService(base_folder=DOC_STORE_ROOT)
    logger.info(f"Document to be ingested: {file_path}")
    ingested_path = doc_service.ingest_from_path(file_path)

    # prepare document parsing and chunking
    text_content = doc_service.parse_document(ingested_path)
    chunks = doc_service.chunk_text(text_content, 1024, 128)

    # prepare metadata
    metadata = [{"source": str(ingested_path), "timestamp": str(time.time_ns())} for _ in chunks]
    logger.info(f"Adding {len(chunks)} embeddings with metadata...")

    # prepare uris for the chunks
    uris = [f"{ingested_path}" for i in range(len(chunks))]

    # prepare Ids for the chunks
    ids = [f"{int(time.time_ns())}_{i}" for i in range(len(chunks))]

    # Initialize vector store and add chunks with metadata
    vector_store = VectorStoreFactory.get_service("chromadb")
    vector_store.add(chunks = chunks, source= str(ingested_path))
    logger.info(f"Added {len(chunks)} chunks in the vector store.")
    results = vector_store.search(["What is the name of the candidate?",], top_k=5)
    print(results)


if __name__ == "__main__":
    files = glob.glob("c:\\temp\\input\\*")
    for file in files:
        print(f"file: {file}")
        ingest_file(file)
