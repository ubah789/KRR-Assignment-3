import logging
import json
from datetime import datetime
import sys
import os
from typing import Dict, Any

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.coordinator import Coordinator
from agents.research_agent import ResearchAgent
from agents.analysis_agent import AnalysisAgent
from agents.memory_agent import MemoryAgent
from memory.vector_store import SimpleVectorStore

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('agent_system.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class MultiAgentSystem:
    def __init__(self):
        logger.info("Initializing Multi-Agent System...")

        # Initialize vector store
        self.vector_store = SimpleVectorStore(dimension=384)

        # Initialize agents
        self.research_agent = ResearchAgent()
        self.analysis_agent = AnalysisAgent()
        self.memory_agent = MemoryAgent(vector_store=self.vector_store)
        self.coordinator = Coordinator(
            research_agent=self.research_agent,
            analysis_agent=self.analysis_agent,
            memory_agent=self.memory_agent
        )

        logger.info("Multi-Agent System initialized successfully")

    def process_query(self, user_query: str) -> Dict[str, Any]:
        """Process user query through the multi-agent system"""
        logger.info(f"Processing query: {user_query}")

        try:
            result = self.coordinator.receive_query(user_query)

            # Log the result
            self._log_result(result)

            return result
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "error": str(e),
                "query": user_query,
                "timestamp": datetime.now().isoformat()
            }

    def _log_result(self, result: Dict[str, Any]):
        """Log processing result"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "query": result.get("query", ""),
            "complexity": result.get("complexity", ""),
            "answer": result.get("answer", ""),
            "source": result.get("source", "coordinator")
        }

        log_file = "query_results.log"
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')

    def run_interactive(self):
        """Run interactive mode"""
        print("\n" + "=" * 60)
        print("Multi-Agent Chat System")
        print("=" * 60)
        print("Type 'exit' to quit, 'history' to see conversation history")
        print("=" * 60)

        while True:
            try:
                user_input = input("\nYou: ").strip()

                if user_input.lower() == 'exit':
                    print("Goodbye!")
                    break
                elif user_input.lower() == 'history':
                    history = self.memory_agent.get_conversation_history(limit=5)
                    if history:
                        print("\nRecent Conversation History:")
                        for i, memory in enumerate(history, 1):
                            print(f"{i}. Q: {memory.get('query', 'N/A')[:50]}...")
                            print(f"   A: {memory.get('answer', 'N/A')[:50]}...")
                    else:
                        print("No conversation history found.")
                    continue
                elif not user_input:
                    continue

                # Process query
                print("\nProcessing...")
                result = self.process_query(user_input)

                # Display result
                print(f"\nSystem: {result.get('answer', 'No response generated.')}")

                # Show additional info if in debug mode
                if 'source' in result and result['source'] == 'memory':
                    print(f"(Retrieved from memory)")

            except KeyboardInterrupt:
                print("\n\nInterrupted. Goodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")


def main():
    """Main entry point"""
    system = MultiAgentSystem()

    # Check for command line arguments
    if len(sys.argv) > 1:
        # Process single query from command line
        query = " ".join(sys.argv[1:])
        result = system.process_query(query)
        print(json.dumps(result, indent=2))
    else:
        # Run interactive mode
        system.run_interactive()


if __name__ == "__main__":
    main()