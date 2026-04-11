import logging
from typing import Sequence

from dotenv import load_dotenv

from services.doc_store_service import DocStoreService
from services.vector_store import VectorStore
from utils.telemetry import clear_trace_id, set_trace_id, telemetry_step, get_trace_id

# Load environment variables
load_dotenv(dotenv_path="c:/temp/.env", verbose=True)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


MODEL_NAME = "gemini-3.1-flash-lite-preview"
PROMPT_TEMPLATE = (
    "Context:\n{context}\n\n"
    "Question: {query}\n\n"
    "Answer the question based on the provided context:"
)
class QueryService:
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


    @telemetry_step(get_trace_id())
    def fetch_context(self, query: str, top_k: int = 5) -> str:
        search_results: Sequence[Sequence[str]] = self.vector_store.search([query], top_k=top_k)
        context_parts = list(search_results[0]) if search_results else []
        return PROMPT_TEMPLATE.format(context="\n\n".join(context_parts), query=query)

    @telemetry_step(get_trace_id())
    def llm_with_rag(self, prompt: str):
        response = self.doc_service.client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        return response

    @telemetry_step(get_trace_id())
    def query_llm(self, query: str, top_k: int = 5) -> str:
        try:
            prompt = self.fetch_context(query, top_k)
            response = self.llm_with_rag(prompt)
            return response.text
        finally:
            clear_trace_id()
