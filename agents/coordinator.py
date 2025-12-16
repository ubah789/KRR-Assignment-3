import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from enum import Enum


class TaskComplexity(Enum):
    SIMPLE = "simple"
    COMPLEX = "complex"
    MULTI_STEP = "multi_step"


class Coordinator:
    def __init__(self, research_agent, analysis_agent, memory_agent):
        self.research_agent = research_agent
        self.analysis_agent = analysis_agent
        self.memory_agent = memory_agent
        self.conversation_history = []
        self.task_planner = TaskPlanner()
        self.logger = logging.getLogger(__name__)

    def receive_query(self, user_query: str) -> Dict[str, Any]:
        """Main entry point for processing user queries"""
        self.logger.info(f"Received query: {user_query}")

        # Store in conversation history
        self._add_to_conversation(user_query, "user")

        # Check memory first for similar queries
        memory_result = self.memory_agent.search_by_topic(user_query)
        if memory_result and len(memory_result) > 0:
            self.logger.info("Found relevant information in memory")
            return self._handle_memory_response(memory_result, user_query)

        # Analyze query complexity
        complexity = self._analyze_complexity(user_query)
        self.logger.info(f"Query complexity: {complexity}")

        # Plan and execute tasks
        plan = self.task_planner.create_plan(user_query, complexity)
        results = self._execute_plan(plan, user_query)

        # Synthesize final answer
        final_answer = self._synthesize_results(results, user_query)

        # Store results in memory
        self._store_results_in_memory(user_query, results, final_answer)

        # Update conversation history
        self._add_to_conversation(final_answer, "system")

        return {
            "query": user_query,
            "complexity": complexity.value,
            "plan": plan,
            "results": results,
            "answer": final_answer,
            "timestamp": datetime.now().isoformat()
        }

    def _analyze_complexity(self, query: str) -> TaskComplexity:
        """Analyze query complexity"""
        query_lower = query.lower()
        complex_keywords = ['compare', 'analyze', 'research', 'summarize', 'recommend']
        multi_step_keywords = ['and', 'then', 'also', 'furthermore']

        complex_count = sum(1 for word in complex_keywords if word in query_lower)

        if complex_count >= 2 or 'compare' in query_lower and 'analyze' in query_lower:
            return TaskComplexity.COMPLEX
        elif any(keyword in query_lower for keyword in multi_step_keywords):
            return TaskComplexity.MULTI_STEP
        else:
            return TaskComplexity.SIMPLE

    def _execute_plan(self, plan: List[Dict], query: str) -> Dict[str, Any]:
        """Execute the task plan"""
        results = {}

        for task in plan:
            task_type = task['type']
            task_description = task['description']

            self.logger.info(f"Executing task: {task_type} - {task_description}")

            if task_type == 'research':
                results['research'] = self.research_agent.research_topic(task_description)
            elif task_type == 'analyze':
                # Pass research results if available
                research_data = results.get('research', {})
                results['analysis'] = self.analysis_agent.analyze_data(
                    task_description,
                    research_data.get('content', []) if research_data else []
                )
            elif task_type == 'memory':
                results['memory'] = self.memory_agent.search_by_topic(task_description)

        return results

    def _synthesize_results(self, results: Dict[str, Any], original_query: str) -> str:
        """Synthesize results from multiple agents"""
        if 'analysis' in results and results['analysis']:
            return results['analysis'].get('conclusion', "Analysis completed.")
        elif 'research' in results and results['research']:
            research_data = results['research'].get('content', [])
            if research_data:
                return f"Found {len(research_data)} relevant items: {', '.join([item.get('title', '') for item in research_data[:3]])}"

        return "I've processed your query, but couldn't generate a detailed response."

    def _store_results_in_memory(self, query: str, results: Dict[str, Any], answer: str):
        """Store results in memory agent"""
        topics = self._extract_topics(query)
        memory_data = {
            'query': query,
            'answer': answer,
            'results': results,
            'topics': topics,
            'timestamp': datetime.now().isoformat(),
            'confidence': 0.8  # Default confidence
        }
        self.memory_agent.store_memory(memory_data)

    def _extract_topics(self, query: str) -> List[str]:
        """Extract topics from query (simplified)"""
        common_topics = ['neural networks', 'machine learning', 'optimization',
                         'transformer', 'reinforcement learning', 'papers', 'research']
        topics = []
        query_lower = query.lower()

        for topic in common_topics:
            if topic in query_lower:
                topics.append(topic)

        if not topics:
            # Simple keyword extraction
            words = query_lower.split()
            topics = [word for word in words if len(word) > 4][:3]

        return topics

    def _add_to_conversation(self, message: str, role: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            'role': role,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })

    def _handle_memory_response(self, memory_result: List[Dict], query: str) -> Dict[str, Any]:
        """Handle response from memory"""
        most_relevant = memory_result[0]
        return {
            "query": query,
            "source": "memory",
            "answer": most_relevant.get('answer', 'No answer found in memory'),
            "previous_timestamp": most_relevant.get('timestamp'),
            "confidence": most_relevant.get('confidence', 0.7)
        }


class TaskPlanner:
    def create_plan(self, query: str, complexity: TaskComplexity) -> List[Dict]:
        """Create execution plan based on query and complexity"""
        plan = []
        query_lower = query.lower()

        if complexity == TaskComplexity.SIMPLE:
            if any(word in query_lower for word in ['what', 'find', 'search', 'information']):
                plan.append({'type': 'research', 'description': query})

        elif complexity == TaskComplexity.COMPLEX:
            if 'compare' in query_lower:
                plan.append({'type': 'research', 'description': 'Find items to compare'})
                plan.append({'type': 'analyze', 'description': 'Compare items'})
            elif 'analyze' in query_lower:
                plan.append({'type': 'research', 'description': query})
                plan.append({'type': 'analyze', 'description': query})

        elif complexity == TaskComplexity.MULTI_STEP:
            # Split by connectors
            if 'and' in query:
                parts = [part.strip() for part in query.split('and')]
                for part in parts:
                    if any(word in part.lower() for word in ['research', 'find', 'search']):
                        plan.append({'type': 'research', 'description': part})
                    elif any(word in part.lower() for word in ['analyze', 'compare', 'summarize']):
                        plan.append({'type': 'analyze', 'description': part})

        # Always check memory at the end
        plan.append({'type': 'memory', 'description': 'Check for related information'})
        return plan