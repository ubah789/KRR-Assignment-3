import json
import logging
from typing import List, Dict, Any
from datetime import datetime


class AnalysisAgent:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.analysis_history = []

    def analyze_data(self, task: str, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze research data"""
        self.logger.info(f"Analyzing data for task: {task}")

        task_lower = task.lower()

        if 'compare' in task_lower:
            return self._perform_comparison(data)
        elif 'summarize' in task_lower:
            return self._perform_summarization(data)
        elif 'analyze' in task_lower:
            return self._perform_general_analysis(data, task)
        else:
            return self._perform_default_analysis(data)

    def _perform_comparison(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compare multiple items"""
        if len(data) < 2:
            return {
                'analysis_type': 'comparison',
                'conclusion': 'Insufficient data for comparison. Need at least 2 items.',
                'confidence': 0.3
            }

        # Extract titles for comparison
        titles = [item.get('title', f'Item {i + 1}') for i, item in enumerate(data[:3])]

        # Simple comparison logic
        comparison_points = []
        for i, item in enumerate(data[:3]):
            content = item.get('content', '')
            word_count = len(content.split())
            keywords = item.get('keywords', [])

            comparison_points.append({
                'item': titles[i],
                'word_count': word_count,
                'keyword_count': len(keywords),
                'main_keywords': keywords[:3]
            })

        # Determine "best" based on word count (simplified)
        best_item = max(comparison_points, key=lambda x: x['word_count'])

        conclusion = f"Comparison of {len(comparison_points)} items. "
        conclusion += f"{best_item['item']} has the most detailed content "
        conclusion += f"({best_item['word_count']} words)."

        return {
            'analysis_type': 'comparison',
            'compared_items': titles,
            'comparison_points': comparison_points,
            'best_item': best_item['item'],
            'reason': 'Most detailed content',
            'conclusion': conclusion,
            'confidence': 0.8,
            'timestamp': datetime.now().isoformat()
        }

    def _perform_summarization(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize research data"""
        if not data:
            return {
                'analysis_type': 'summarization',
                'conclusion': 'No data available for summarization.',
                'confidence': 0.2
            }

        # Combine content
        all_content = ' '.join([item.get('content', '') for item in data[:3]])
        words = all_content.split()

        # Simple summarization (first 50 words)
        summary = ' '.join(words[:50]) + ('...' if len(words) > 50 else '')

        # Extract key topics
        keyword_freq = {}
        for item in data[:3]:
            for keyword in item.get('keywords', []):
                keyword_freq[keyword] = keyword_freq.get(keyword, 0) + 1

        top_keywords = sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True)[:5]

        conclusion = f"Summary of {len(data)} research items. "
        conclusion += f"Key topics: {', '.join([k for k, _ in top_keywords])}. "
        conclusion += f"Summary: {summary}"

        return {
            'analysis_type': 'summarization',
            'item_count': len(data),
            'summary': summary,
            'top_keywords': [k for k, _ in top_keywords],
            'conclusion': conclusion,
            'confidence': 0.75,
            'timestamp': datetime.now().isoformat()
        }

    def _perform_general_analysis(self, data: List[Dict[str, Any]], task: str) -> Dict[str, Any]:
        """Perform general analysis"""
        if not data:
            return {
                'analysis_type': 'general',
                'conclusion': 'No data available for analysis.',
                'confidence': 0.2
            }

        # Count statistics
        total_items = len(data)
        avg_word_count = sum(len(item.get('content', '').split()) for item in data) / max(total_items, 1)

        # Find most common category/source
        sources = {}
        for item in data:
            source = item.get('source', 'unknown')
            sources[source] = sources.get(source, 0) + 1

        most_common_source = max(sources.items(), key=lambda x: x[1])[0] if sources else 'unknown'

        conclusion = f"Analysis of {total_items} research items. "
        conclusion += f"Average content length: {avg_word_count:.1f} words. "
        conclusion += f"Most common source: {most_common_source}. "
        conclusion += f"Task: {task}"

        return {
            'analysis_type': 'general',
            'total_items': total_items,
            'avg_word_count': avg_word_count,
            'most_common_source': most_common_source,
            'conclusion': conclusion,
            'confidence': 0.7,
            'timestamp': datetime.now().isoformat()
        }

    def _perform_default_analysis(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Default analysis when no specific task is detected"""
        return self._perform_general_analysis(data, "default analysis")