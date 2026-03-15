# Set up logging
import logging
from typing import List

from google import genai
from google.genai import types

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmbeddingService:
    _instance = None

    def __new__(cls, model: str):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
        return cls._instance

    def __init__(self, model: str):
        if not hasattr(self, '_initialized'):
            self.model = model
            self.client = genai.Client()
            self._initialized = True
            logger.info(f"EmbeddingService initialized with model: {self.model}")

    def embed_texts(self, texts: List[str], task_type: str = "SEMANTIC_SIMILARITY") -> List[List[float]]:
        logger.info(f"Embedding {len(texts)} texts with task_type={task_type}")
        result = self.client.models.embed_content(
            model=self.model,
            contents=texts,
            config=types.EmbedContentConfig(task_type=task_type)
        )
        embeddings = [e.values for e in result.embeddings]
        logger.info(f"Generated {len(embeddings)} embeddings, dimension: {len(embeddings[0]) if embeddings else 0}")
        return embeddings

    def embed_query(self, query: List[str], task_type: str = "SEMANTIC_SIMILARITY") -> list[list[float]]:
        """
        Generate embedding for a single query string.

        :param query: The query string to embed
        :param task_type: The task type for embedding (default: SEMANTIC_SIMILARITY)
        :return: The embedding vector as a list of floats
        """
        logger.info(f"Embedding query: '{query}...'")
        embeddings = self.embed_texts(query, task_type)
        logger.debug(f"Query embedding dimension: {len(embeddings[0])}")
        return embeddings
