from config import app_config
from services.impl.chromadb_svcs import ChromaDbServices
from services.impl.faiss_svcs import FaissService
from services.impl.qdrant_svcs import QdrantService
from services.vector_store import VectorStore


# Factory class
class VectorStoreFactory:
    @staticmethod
    def get_service(service_type: str) -> VectorStore:
        if service_type.lower() == "chromadb":
            index_path = f"{app_config.CHROMADB_INDEX}"
            print(f"index path: {index_path}")
            return ChromaDbServices(index_path)
        elif service_type.lower() == "faiss":
            index_path = f"{app_config.FAISS_INDEX}"
            print(f"index path: {index_path}")
            return FaissService(index_path)
        elif service_type.lower() == "qdrant":
            index_path = f"{app_config.QDRANT_INDEX}"
            print(f"index path: {index_path}")
            return QdrantService(index_path)
        else:
            raise ValueError(f"Unknown service type: {service_type}")
