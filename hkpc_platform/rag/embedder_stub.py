class StubEmbedder:
    """Stub embedder for development - uses simple text similarity"""
    
    def __init__(self):
        self.model_name = "stub-embedder-v1"
    
    def encode(self, texts):
        """Generate simple hash-based embeddings"""
        embeddings = []
        for text in texts:
            # Create a simple embedding based on character frequencies
            embedding = []
            for i in range(16):  # 16-dimensional embedding
                char_sum = sum(ord(c) for c in text if ord(c) < 256)
                val = ((char_sum * (i + 1)) % 1000) / 1000.0
                embedding.append(val)
            embeddings.append(embedding)
        return embeddings
    
    def similarity(self, emb1, emb2):
        """Calculate cosine similarity between embeddings"""
        if len(emb1) != len(emb2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(emb1, emb2))
        norm1 = sum(a * a for a in emb1) ** 0.5
        norm2 = sum(b * b for b in emb2) ** 0.5
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
            
        return dot_product / (norm1 * norm2)