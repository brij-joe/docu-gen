import glob
import logging
import time
from typing import List

from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct
from qdrant_client.models import VectorParams, Distance

from config.app_config import DOC_STORE_ROOT, TASK_TYPE, QDRANT_INDEX, EMBEDDING_MODEL
from services.doc_store_service import DocStoreService
from services.embedding_service import EmbeddingService
from services.vector_store import VectorStore
from utils.seq_gen import SeqGen

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QdrantService(VectorStore):
    _instance = None

    def __new__(cls, index_path):
        if cls._instance is None:
            cls._instance = super(QdrantService, cls).__new__(cls)
        return cls._instance

    def __init__(self, index_path):
        if not hasattr(self, '_initialized'):
            self.collection_name = "embeddings"  # Default collection name
            self.client = None
            self.index_path = index_path  # Default path for saving/loading index
            self._init_collection()
            self.seq_gen = SeqGen()
            self.embedding_service = EmbeddingService(model=EMBEDDING_MODEL)
            self._initialized = True
            logger.info(f"QdrantService initialized with index path: {self.index_path}")

    def _init_collection(self):
        # This method can be used to initialize the collection if needed
        if not self.client:
            # Initialize a persistent client
            # Connect to a local Qdrant server (default ports: 6333 for HTTP, 6334 for gRPC)
            self.client = QdrantClient(path=self.index_path, prefer_grpc=False)
            if not self.client.collection_exists(self.collection_name):
                self.collection = self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=3072, distance=Distance.COSINE, )
                    # Assuming embedding dimension is 3072,
                )

    def add(self, chunks: List[str], source: str = None):
        logger.info(f"Adding document chunks to qdrant index.")

        if not chunks:
            logger.warning("No document chunks to add!")
            return

        embeddings: List[List[float]] = []
        embeddings = []
        for chunk in chunks:
            embeddings.append(self.embedding_service.embed_texts(texts=[chunk, ], task_type=TASK_TYPE))

        points = [
            PointStruct(
                id=self.seq_gen.get_next(),
                vector=vector,
                # Add metadata (payload) to each point for filtering
                payload={"document": chunks[i], "source": source, "timestamp": str(time.time_ns())}
            )
            for i, vector in enumerate(embeddings)
        ]

        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )

    def search(self, query_text: List[str], top_k: int = 5):

        search_results = self.client.query_points(
            collection_name=self.collection_name,
            query=self.embedding_service.embed_query(query_text[0], task_type=TASK_TYPE),
            limit=top_k  # Return top_k the closest points
        )
        return search_results


if __name__ == "__main__":
    # load environment variables
    load_dotenv("C:/temp/.env", verbose=True)

    # Example usage
    qdrant_service = QdrantService(index_path=QDRANT_INDEX)

    # Add some example chunks
    doc_service = DocStoreService(base_folder=DOC_STORE_ROOT)
    files = glob.glob("c:/temp/data/*")
    for f in files:
        dest_path = doc_service.ingest_from_path(f)
        text_content = doc_service.parse_document(file_path=str(dest_path))
        chunks = doc_service.chunk_text(text=text_content, chunk_size=1024, chunk_overlap=128)
        qdrant_service.add(chunks=chunks, source=str(dest_path))

    # Search for similar texts
    query = ["What is the best approach to invest in stocks?"]
    search_results = qdrant_service.search(query_text=query, top_k=2)
    print(search_results)
