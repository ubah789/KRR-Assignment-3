import numpy as np
import json
import pickle
from typing import List, Dict, Any
import os


class SimpleVectorStore:
    """Simplified vector store for demonstration"""

    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.vectors = []
        self.metadata = []
        self.index = {}

    def add_vector(self, vector: List[float], metadata: Dict[str, Any]) -> str:
        """Add a vector with metadata"""
        vector_id = f"vec_{len(self.vectors)}"

        # Ensure vector has correct dimension
        if len(vector) != self.dimension:
            # Pad or truncate
            if len(vector) > self.dimension:
                vector = vector[:self.dimension]
            else:
                vector = vector + [0.0] * (self.dimension - len(vector))

        self.vectors.append(vector)
        self.metadata.append(metadata)
        self.index[vector_id] = len(self.vectors) - 1

        return vector_id

    def search_similar(self, query_vector: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """Search for similar vectors"""
        if not self.vectors:
            return []

        # Calculate similarities
        similarities = []
        for i, vector in enumerate(self.vectors):
            similarity = self._cosine_similarity(query_vector, vector)
            similarities.append((i, similarity))

        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)

        # Return top_k results
        results = []
        for i, similarity in similarities[:top_k]:
            results.append({
                'metadata': self.metadata[i],
                'similarity': similarity,
                'vector_id': f"vec_{i}"
            })

        return results

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)

    def save(self, filepath: str):
        """Save vector store to file"""
        data = {
            'vectors': self.vectors,
            'metadata': self.metadata,
            'dimension': self.dimension
        }

        with open(filepath, 'wb') as f:
            pickle.dump(data, f)

    def load(self, filepath: str):
        """Load vector store from file"""
        if os.path.exists(filepath):
            with open(filepath, 'rb') as f:
                data = pickle.load(f)
                self.vectors = data['vectors']
                self.metadata = data['metadata']
                self.dimension = data['dimension']

                # Rebuild index
                self.index = {f"vec_{i}": i for i in range(len(self.vectors))}