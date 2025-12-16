import json
import logging
import hashlib
from typing import List, Dict, Any, Optional
from datetime import datetime
import numpy as np


class MemoryAgent:
    def __init__(self, vector_store=None):
        self.memory_store = []
        self.vector_store = vector_store
        self.logger = logging.getLogger(__name__)
        self.memory_index = {}  # Simple index for faster lookups

    def store_memory(self, memory_data: Dict[str, Any]) -> str:
        """Store memory with structured data"""
        # Generate unique ID
        memory_id = hashlib.md5(
            f"{memory_data.get('query', '')}{datetime.now().isoformat()}".encode()
        ).hexdigest()[:8]

        # Add metadata
        memory_data['memory_id'] = memory_id
        memory_data['store_timestamp'] = datetime.now().isoformat()

        # Ensure required fields
        if 'topics' not in memory_data:
            memory_data['topics'] = []

        if 'confidence' not in memory_data:
            memory_data['confidence'] = 0.5

        # Store in memory
        self.memory_store.append(memory_data)

        # Update index
        for topic in memory_data.get('topics', []):
            if topic not in self.memory_index:
                self.memory_index[topic] = []
            self.memory_index[topic].append(memory_id)

        self.logger.info(f"Stored memory with ID: {memory_id}")
        return memory_id

    def search_by_topic(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Search memories by topic/keywords"""
        self.logger.info(f"Searching memory for: {query}")

        query_lower = query.lower()
        results = []

        # Extract potential topics from query
        query_topics = self._extract_topics_from_query(query)

        # Search in index
        for topic in query_topics:
            if topic in self.memory_index:
                for memory_id in self.memory_index[topic]:
                    memory = self._get_memory_by_id(memory_id)
                    if memory:
                        # Calculate relevance score
                        relevance = self._calculate_relevance(memory, query)
                        memory['relevance_score'] = relevance
                        results.append(memory)

        # Also search in all memories for keywords
        for memory in self.memory_store[-50:]:  # Search recent 50 memories
            if memory in results:
                continue

            relevance = self._calculate_relevance(memory, query)
            if relevance > 0.3:  # Threshold
                memory['relevance_score'] = relevance
                results.append(memory)

        # Sort by relevance and return top_k
        results.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        return results[:top_k]

    def search_by_vector_similarity(self, query_embedding: List[float], top_k: int = 3) -> List[Dict[str, Any]]:
        """Search using vector similarity (simplified implementation)"""
        if not self.vector_store or not self.memory_store:
            return []

        # Simplified vector similarity search
        results = []
        for memory in self.memory_store:
            if 'embedding' in memory:
                # Calculate cosine similarity (simplified)
                similarity = self._cosine_similarity(query_embedding, memory['embedding'])
                if similarity > 0.5:  # Threshold
                    memory['vector_similarity'] = similarity
                    results.append(memory)

        results.sort(key=lambda x: x.get('vector_similarity', 0), reverse=True)
        return results[:top_k]

    def get_conversation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent conversation history"""
        # Filter memories that are conversation entries
        conversations = [
            memory for memory in self.memory_store
            if 'query' in memory and 'answer' in memory
        ]
        return conversations[-limit:]

    def get_agent_state(self, agent_name: str) -> List[Dict[str, Any]]:
        """Get state/memories for a specific agent"""
        agent_memories = []
        for memory in self.memory_store:
            # Check which agent contributed to this memory
            if 'results' in memory:
                for agent_type, result in memory['results'].items():
                    if agent_name.lower() in agent_type.lower():
                        agent_memories.append({
                            'memory_id': memory.get('memory_id'),
                            'timestamp': memory.get('timestamp'),
                            'query': memory.get('query'),
                            'agent_contribution': result
                        })

        return agent_memories

    def _extract_topics_from_query(self, query: str) -> List[str]:
        """Extract topics from query"""
        common_topics = [
            'neural network', 'machine learning', 'ai', 'deep learning',
            'optimization', 'transformer', 'reinforcement learning',
            'research', 'paper', 'analysis', 'compare', 'algorithm'
        ]

        topics = []
        query_lower = query.lower()

        for topic in common_topics:
            if topic in query_lower:
                topics.append(topic)

        # Also extract significant words
        words = query_lower.split()
        for word in words:
            if len(word) > 5 and word not in topics:
                topics.append(word)

        return list(set(topics))[:5]  # Return up to 5 unique topics

    def _calculate_relevance(self, memory: Dict[str, Any], query: str) -> float:
        """Calculate relevance score between memory and query"""
        relevance = 0.0
        query_lower = query.lower()

        # Check query in memory fields
        memory_fields_to_check = ['query', 'answer', 'topics']

        for field in memory_fields_to_check:
            if field in memory:
                field_value = str(memory[field]).lower()
                if query_lower in field_value:
                    relevance += 0.4

        # Check topic overlap
        memory_topics = [str(topic).lower() for topic in memory.get('topics', [])]
        query_words = query_lower.split()

        topic_overlap = len(set(memory_topics) & set(query_words))
        relevance += topic_overlap * 0.1

        # Recency bonus (more recent memories are more relevant)
        if 'timestamp' in memory:
            try:
                memory_time = datetime.fromisoformat(memory['timestamp'])
                hours_ago = (datetime.now() - memory_time).total_seconds() / 3600
                recency_bonus = max(0, 1 - (hours_ago / 168))  # Week decay
                relevance += recency_bonus * 0.2
            except:
                pass

        return min(relevance, 1.0)

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        if not vec1 or not vec2 or len(vec1) != len(vec2):
            return 0.0

        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = np.sqrt(sum(a * a for a in vec1))
        norm2 = np.sqrt(sum(b * b for b in vec2))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)

    def _get_memory_by_id(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """Get memory by ID"""
        for memory in self.memory_store:
            if memory.get('memory_id') == memory_id:
                return memory
        return None