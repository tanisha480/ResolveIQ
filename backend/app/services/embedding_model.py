
from functools import lru_cache

from sentence_transformers import SentenceTransformer


@lru_cache(maxsize=1)
def get_embedding_model():
    """
    Load the ResolveIQ embedding model once
    and reuse it across RAG and SignalMesh.
    """

    print("Loading shared ResolveIQ embedding model...")

    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("Shared ResolveIQ embedding model loaded!")

    return model
