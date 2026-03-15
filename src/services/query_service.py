import logging

from dotenv import load_dotenv

from services.doc_store_service import DocStoreService
from services.vector_store import VectorStore

# Load environment variables
load_dotenv(dotenv_path="c:/temp/.env", verbose=True)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QueryService():
    """
    Service for executing queries using Retrieval-Augmented Generation (RAG) with an LLM.
    """

    def __init__(self, doc_service: DocStoreService, vector_store: VectorStore):
        """
        Initialize the QueryService.

        :param doc_service: Instance of DocService for embedding and LLM access
        :param vector_store: Instance of VectorServices for vector search
        """
        self.doc_service = doc_service
        self.vector_store = vector_store
        logger.info("QueryService initialized with DocStoreService and VectorStoreServices")

    def query_with_rag(self, query: str, top_k: int = 5) -> str:
        """
        Execute a query using RAG: retrieve relevant context from vector store and generate response with LLM.

        :param query: The user's query string
        :param top_k: Number of top similar chunks to retrieve
        :return: The generated response from the LLM
        """
        logger.info(f"Starting RAG query for: '{query}' with top_k={top_k}")

        # Retrieve relevant context from the vector store
        context = self.retrieve_context(query, top_k)
        logger.info(f"Retrieved context : {context}")

        # Create the prompt for the LLM
        prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer the question based on the provided context:"
        logger.debug(f"Generated prompt: {prompt[:200]}...")  # Log first 200 chars

        # Generate response using the LLM
        response = self.doc_service.client.models.generate_content(model="gemini-3.1-flash-lite-preview",
                                                                   contents=prompt)
        return response.text

    def retrieve_context(self, query: str, top_k: int = 5) -> list[str]:
        """
        Retrieve relevant context for a query without generating a response.

        :param query: The user's query string
        :param top_k: Number of top similar chunks to retrieve
        :return: The concatenated context string
        """
        logger.info(f"Retrieving context for query: '{query}' with top_k={top_k}")

        context_parts = self.vector_store.search([query, ], top_k=5)
        for idx, part in enumerate(context_parts[0]):
            logger.debug(f"Context part {idx}: {part[:100]}...")  # Log first 100 chars of each part

        logger.info(f"Vector search returned {context_parts[0]} results")
        context = [f"{chunk}" for chunk in context_parts[0]]
        logger.info(f"Concatenated context with {len(context)} parts")

        return context
