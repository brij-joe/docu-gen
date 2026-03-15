import glob
import logging
import time
from typing import List, Dict, Any, Tuple

import chromadb
from dotenv import load_dotenv

from config.app_config import CHROMADB_INDEX, DOC_STORE_ROOT
from services.doc_store_service import DocStoreService
from services.vector_store import VectorStore
from utils.seq_gen import SeqGen

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ChromaDbServices(VectorStore):
    _instance = None

    def __new__(cls, index_path):
        if cls._instance is None:
            cls._instance = super(ChromaDbServices, cls).__new__(cls)
        return cls._instance

    def __init__(self, index_path):
        if not hasattr(self, '_initialized'):
            self.index_path = index_path  # Default path for saving/loading index
            self.collection = None
            self.client = None
            self._init_collection()
            self._initialized = True
            logger.info(f"ChromaDbServices initialized with index path: {self.index_path}")

    def _init_collection(self):
        # This method can be used to initialize the collection if needed
        if not self.collection:
            # Initialize a persistent client
            self.client = chromadb.PersistentClient(path=self.index_path)
            # Create or get a collection
            self.collection = self.client.get_or_create_collection(name="embeddings")

    def add(self, chunks: List[str], source: str = None):
        logger.info(f"Adding document chunks to chromadb index.")

        if not chunks:
            logger.warning("No document chunks to add!")
            return

        # Prepare IDs for each chunk
        ids = [f"{str(SeqGen().get_next())}" for i in range(len(chunks))]

        # Prepare metadata for each chunk
        metadata = [{"source": source, "timestamp": str(time.time_ns())} for _ in chunks]

        self.collection.add(ids=ids, documents=chunks, metadatas=metadata, uris=None)
        logger.info(f"Added {len(chunks)} embeddings with IDs to chromadb index")

    def search(self, query_text: List[str], top_k: int = 5) -> List[Tuple[int, float, Dict[str, Any]]]:
        logger.info(f"Searching for top {top_k} similar texts in chromadb vector store")
        results = self.collection.query(query_texts=query_text, n_results=top_k)
        response = results.get("documents")
        logger.debug(f"ChromaDB search returned {len(response)} results.")
        return response


if __name__ == "__main__":
    # load environment variables
    load_dotenv("C:/temp/.env", verbose=True)

    # Example usage
    chroma_service = ChromaDbServices(index_path=CHROMADB_INDEX)

    # Add some example chunks
    doc_service = DocStoreService(base_folder=DOC_STORE_ROOT)
    files = glob.glob("c:/temp/data/*")
    for f in files:
        dest_path = doc_service.ingest_from_path(f)
        text_content = doc_service.parse_document(file_path=str(dest_path))
        texts = doc_service.chunk_text(text=text_content, chunk_size=1024, chunk_overlap=128)
        chroma_service.add(chunks=texts, source="dest_path")

    # Search for similar texts
    query = ["What is the best approach to invest in stocks?"]
    search_results = chroma_service.search(query_text=query, top_k=2)
    print(search_results)
