import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Tuple

import faiss
import numpy as np

from config.app_config import TASK_TYPE, EMBEDDING_MODEL
from services.embedding_service import EmbeddingService
from services.vector_store import VectorStore
from src.utils.seq_gen import SeqGen

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FaissService(VectorStore):
    _instance = None

    def __new__(cls, index_path):
        if cls._instance is None:
            cls._instance = super(FaissService, cls).__new__(cls)
        return cls._instance

    def __init__(self, index_path):
        if not hasattr(self, '_initialized'):
            self.index_path = index_path  # Default path for saving/loading index
            self.index = None
            self._load_index()  # if exists, load the index
            self.metadata_path = Path(index_path).with_suffix('.json')
            self.id_to_meta: Dict[str, Dict[str, Any]] = {}
            self._load_metadata()  # if exists, load the metadata
            self.embedding_service = EmbeddingService(model=EMBEDDING_MODEL)
            self._initialized = True
            logger.info(f"VectorStoreServices initialized with index path: {self.index_path}")

    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Tuple[int, float, Dict[str, Any]]]:
        """
        Search for the most similar embeddings.

        :param query_embedding: Query embedding vector
        :param top_k: Number of top results to return
        :return: List of tuples (index, score, metadata)
        """
        logger.info(f"Searching for top {top_k} similar embeddings")
        query_np = np.array([query_embedding], dtype=np.float32)
        faiss.normalize_L2(query_np)

        scores, indices = self.index.search(query_np, top_k)
        logger.debug(f"FAISS search returned {len(indices[0])} results")

        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1:  # Valid index
                score = float(scores[0][i])
                meta = self.id_to_meta[str(idx)]
                results.append((int(idx), score, meta))
                logger.debug(f"Result {i + 1}: ID={idx}, score={score:.4f}")

        logger.info(f"Search completed, returned {len(results)} valid results")
        return results

    def add(self, chunks: List[str], source: str = None):
        logger.info(f"Adding {len(chunks)} embeddings to faiss vector store")

        if chunks is None:
            logger.warning("No embeddings to add")
            return

        metadata: List[Dict[str, Any]] = [{"chunk": chunk, "source": source, "timestamp": str(SeqGen().get_next())} for
                                          chunk in chunks]
        embeddings = [self.embedding_service.embed_texts(texts=[chunk, ], task_type=TASK_TYPE) for chunk in chunks]
        dimension = len(embeddings[0])

        if self.index is None:
            self.index = faiss.IndexIDMap(faiss.IndexFlatIP(dimension))  # Inner product for cosine similarity
            logger.info("Created new FAISS index")

        # Generate unique UUIDs as IDs
        seq_gen = SeqGen()
        vector_ids = np.array([seq_gen.get_next() for _ in range(len(embeddings))], dtype=np.intp)
        logger.debug(f"Generated vector IDs: {vector_ids}")

        # Normalize embeddings for cosine similarity
        embeddings_np = np.array(embeddings, dtype=np.float32)
        faiss.normalize_L2(embeddings_np)
        logger.debug("Normalized embeddings for cosine similarity")

        # Add to index with IDs
        vector_ids_np = np.array(vector_ids, dtype=np.intp)
        self.index.add_with_ids(embeddings_np, vector_ids_np)
        logger.info(f"Added {len(embeddings)} embeddings with IDs to FAISS index")

        # Store metadata with IDs
        for seq, meta in zip(vector_ids_np, metadata):
            self.id_to_meta[str(seq)] = meta

        logger.info(f"Stored metadata for {len(metadata)} embeddings")
        self._save_index_metadata()

    def _save_index_metadata(self, file_path: str = None):
        """
        Save the FAISS index to disk.

        :param file_path: Path to save the index
        """
        if file_path is None:
            file_path = self.index_path

        faiss.write_index(self.index, file_path)
        logger.info(f"Saved FAISS index to {file_path}")
        # Note: Metadata is not saved with FAISS, you'd need to save it separately (e.g., as JSON)
        self._save_metadata()

    def _load_index(self, file_path: str = None):
        """
        Load the FAISS index from disk.

        :param file_path: Path to load the index from
        """
        if file_path is None:
            file_path = self.index_path

        if not Path(file_path).is_file():
            logger.info(f"FAISS index file not found: {file_path}, starting with empty index")
            self.index = None
            return

        self.index = faiss.read_index(file_path)  # Note: Metadata needs to be loaded separately
        logger.info(f"Loaded FAISS index from {file_path}")

    def _load_metadata(self, file_path: str = None):
        """
        Load metadata from a JSON file.

        :param file_path: Path to the JSON file
        """
        if file_path is None:
            file_path = self.metadata_path

        if not Path(file_path).is_file():
            logger.info(f"Metadata file not found: {file_path}, starting with empty metadata")
            self.id_to_meta = {}
            return

        with open(file_path, 'r') as f:
            self.id_to_meta = json.load(f)
        logger.info(f"Loaded metadata from {file_path}, {len(self.id_to_meta)} entries")

    def _save_metadata(self, file_path: str = None):
        """
        Save metadata to a JSON file.

        :param file_path: Path to the JSON file
        """
        if file_path is None:
            file_path = self.metadata_path

        with open(file_path, 'w') as f:
            json.dump(self.id_to_meta, f, indent=4)
        logger.info(f"Saved metadata to {file_path}, {len(self.id_to_meta)} entries")
