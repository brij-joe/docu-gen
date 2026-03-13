from dotenv import load_dotenv
from .doc_store_service import DocStoreService
from .vector_store_service import VectorStoreServices
import logging

# Load environment variables
load_dotenv(verbose=True)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QueryService:
    """
    Service for executing queries using Retrieval-Augmented Generation (RAG) with an LLM.
    """

    def __init__(self, doc_service: DocStoreService, vector_store: VectorStoreServices):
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
        logger.info(f"Retrieved context length: {len(context)} characters")

        # Create the prompt for the LLM
        prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer the question based on the provided context:"
        logger.debug(f"Generated prompt: {prompt[:200]}...")  # Log first 200 chars

        # Generate response using the LLM
        response = self.doc_service.client.models.generate_content(
            model="gemini-3.1-flash-lite-preview",
            contents=prompt
        )
        return response.text

    def retrieve_context(self, query: str, top_k: int = 5) -> str:
        """
        Retrieve relevant context for a query without generating a response.

        :param query: The user's query string
        :param top_k: Number of top similar chunks to retrieve
        :return: The concatenated context string
        """
        logger.info(f"Retrieving context for query: '{query}' with top_k={top_k}")

        query_embedding = self.doc_service.embed_query(query)
        logger.debug(f"Generated query embedding with dimension: {len(query_embedding)}")

        search_results = self.vector_store.search(query_embedding, top_k)
        logger.info(f"Vector search returned {len(search_results)} results")

        context_parts = []
        for i, (_, score, metadata) in enumerate(search_results):
            if 'chunk' in metadata:
                context_parts.append(metadata['chunk'])
                logger.debug(f"Result {i+1}: score={score:.4f}, chunk length={len(metadata['chunk'])}")

        context = "\n".join(context_parts)
        logger.info(f"Concatenated context with {len(context_parts)} parts")

        return context
