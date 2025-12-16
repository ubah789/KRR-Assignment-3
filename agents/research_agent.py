import json
import logging
from typing import List, Dict, Any
from datetime import datetime


class ResearchAgent:
    def __init__(self, knowledge_base: Dict[str, Any] = None):
        self.knowledge_base = knowledge_base or self._load_default_knowledge_base()
        self.logger = logging.getLogger(__name__)
        self.search_history = []

    def research_topic(self, topic: str) -> Dict[str, Any]:
        """Simulate web search/research on a topic"""
        self.logger.info(f"Researching topic: {topic}")

        # Search in knowledge base
        results = self._search_knowledge_base(topic)

        # Simulate web search (mock)
        web_results = self._simulate_web_search(topic)

        # Combine results
        all_results = results + web_results

        response = {
            'topic': topic,
            'content': all_results,
            'count': len(all_results),
            'timestamp': datetime.now().isoformat(),
            'confidence': self._calculate_confidence(topic, all_results),
            'source': 'knowledge_base + simulated_web_search'
        }

        self.search_history.append(response)
        return response

    def _search_knowledge_base(self, topic: str) -> List[Dict[str, Any]]:
        """Search in pre-loaded knowledge base"""
        topic_lower = topic.lower()
        results = []

        for category, items in self.knowledge_base.items():
            for item in items:
                if (topic_lower in item.get('title', '').lower() or
                        topic_lower in item.get('content', '').lower() or
                        any(topic_lower in keyword.lower() for keyword in item.get('keywords', []))):
                    results.append({
                        'title': item.get('title', ''),
                        'content': item.get('content', ''),
                        'category': category,
                        'source': 'knowledge_base',
                        'keywords': item.get('keywords', [])
                    })

        return results[:5]  # Return top 5 results

    def _simulate_web_search(self, topic: str) -> List[Dict[str, Any]]:
        """Simulate web search results"""
        # Mock data for different topics
        mock_data = {
            'neural networks': [
                {
                    'title': 'Introduction to Neural Networks',
                    'content': 'Neural networks are computing systems inspired by biological neural networks.',
                    'source': 'simulated_web',
                    'relevance_score': 0.9,
                    'keywords': ['neural networks', 'deep learning', 'ai']
                },
                {
                    'title': 'Types of Neural Networks',
                    'content': 'Common types include CNN, RNN, LSTM, and Transformer networks.',
                    'source': 'simulated_web',
                    'relevance_score': 0.8,
                    'keywords': ['CNN', 'RNN', 'LSTM', 'transformer']
                }
            ],
            'machine learning': [
                {
                    'title': 'Machine Learning Overview',
                    'content': 'Machine learning is a subset of AI that enables systems to learn from data.',
                    'source': 'simulated_web',
                    'relevance_score': 0.95,
                    'keywords': ['machine learning', 'ai', 'algorithms']
                }
            ],
            'optimization': [
                {
                    'title': 'Optimization Techniques in ML',
                    'content': 'Common techniques include Gradient Descent, Adam, and RMSProp.',
                    'source': 'simulated_web',
                    'relevance_score': 0.85,
                    'keywords': ['optimization', 'gradient descent', 'adam']
                }
            ]
        }

        # Find relevant mock data
        results = []
        topic_lower = topic.lower()

        for key, items in mock_data.items():
            if key in topic_lower:
                results.extend(items)

        # Add generic results if no specific match
        if not results:
            results.append({
                'title': f'Information about {topic}',
                'content': f'This is simulated research data about {topic}.',
                'source': 'simulated_web',
                'relevance_score': 0.7,
                'keywords': [topic]
            })

        return results

    def _calculate_confidence(self, topic: str, results: List[Dict]) -> float:
        """Calculate confidence score for research results"""
        if not results:
            return 0.3

        # Simple confidence calculation
        base_confidence = 0.5
        result_count_bonus = min(len(results) * 0.1, 0.3)
        relevance_bonus = 0.0

        for result in results:
            if 'relevance_score' in result:
                relevance_bonus = max(relevance_bonus, result['relevance_score'] * 0.2)

        return min(base_confidence + result_count_bonus + relevance_bonus, 1.0)

    def _load_default_knowledge_base(self) -> Dict[str, Any]:
        """Load default knowledge base"""
        return {
            'neural_networks': [
                {
                    'title': 'Feedforward Neural Networks',
                    'content': 'Simplest type of artificial neural network.',
                    'keywords': ['feedforward', 'perceptron', 'ann']
                },
                {
                    'title': 'Convolutional Neural Networks',
                    'content': 'Specialized for processing grid-like data such as images.',
                    'keywords': ['CNN', 'convolution', 'computer vision']
                }
            ],
            'machine_learning': [
                {
                    'title': 'Supervised Learning',
                    'content': 'Learning with labeled training data.',
                    'keywords': ['supervised', 'classification', 'regression']
                },
                {
                    'title': 'Unsupervised Learning',
                    'content': 'Finding patterns in unlabeled data.',
                    'keywords': ['unsupervised', 'clustering', 'dimensionality reduction']
                }
            ]
        }