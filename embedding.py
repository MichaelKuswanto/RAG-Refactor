import random


class EmbeddingService:
    """Small deterministic fake embedding service used for demos and testing."""

    def __init__(self, dim: int = 128):
        self.dim = dim

    def embed(self, text: str):
        # Seed based on input so it's "deterministic"
        random.seed(abs(hash(text)) % 10000)
        return [random.random() for _ in range(self.dim)]
