# Base Service class
from abc import ABC, abstractmethod
from typing import List


class VectorStore(ABC):

    @abstractmethod
    def add(self, chunks: List[str], source: str = None):
        pass

    @abstractmethod
    def search(self, query_text: List[str], top_k: int = 5):
        pass
