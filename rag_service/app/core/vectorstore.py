import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from app.core.config import settings


class VectorStore:
    _instance = None
    _client = None
    _collection = None
    _embedding_model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._client is None:
            self._initialize()

    def _initialize(self):
        self._client = chromadb.Client(
            Settings(
                persist_directory=settings.vector_store_path,
                anonymized_telemetry=False
            )
        )

        self._collection = self._client.get_or_create_collection(
            name="documents",
            metadata={"description": "Document chunks for RAG"}
        )

        self._embedding_model = SentenceTransformer(settings.embedding_model)

    @property
    def collection(self):
        return self._collection

    def embed_text(self, text: str) -> list:
        return self._embedding_model.encode(text).tolist()

    def embed_texts(self, texts: list[str]) -> list:
        embeddings = self._embedding_model.encode(texts)
        return [emb.tolist() for emb in embeddings]


vector_store = VectorStore()
