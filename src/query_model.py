import logging

from dotenv import load_dotenv

from services.doc_store_service import DocStoreService
from services.query_service import QueryService
from services.vector_store_service import VectorStoreServices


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
    vector_store = VectorStoreServices(vector_store_root=VECTOR_STORE_ROOT)

    # query the document store with RAG
    llm_query = QueryService(doc_service, vector_store)
    response = llm_query.query_with_rag("Summarize Brijesh's skills?", top_k=5)
    print(f"Search response for query: {response}")

if __name__ == "__main__":
  main()
