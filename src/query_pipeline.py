import logging

from dotenv import load_dotenv

import config.app_config
from services.doc_store_service import DocStoreService
from services.query_service import QueryService
from services.vector_store_factory import VectorStoreFactory

# load environment variables
load_dotenv("C:/temp/.env", verbose=True)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    # Initialize document service and ingest a document
    doc_service = DocStoreService(base_folder=config.app_config.DOC_STORE_ROOT)
    vector_store = VectorStoreFactory.get_service(service_type="chromadb")

    # query the document store with RAG
    llm_query = QueryService(doc_service, vector_store)
    response = llm_query.query_with_rag("What is the best strategy if stock prices fall?", top_k=5)
    print(f"Search response for query: {response}")


if __name__ == "__main__":
    main()
