from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import logging
from datetime import datetime
import os
import sys

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Sample agent system for demo
class MockAgentSystem:
    def __init__(self):
        self.conversation_history = []
        self.memory = []
        self.stats = {
            "total_queries": 0,
            "memory_items": 0,
            "avg_response_time": 0.5,
            "success_rate": 100
        }

    def process_query(self, query):
        """Process query with mock agents"""
        import time
        import random

        start_time = time.time()

        # Simulate agent processing
        agents_involved = ["Coordinator"]

        if "research" in query.lower() or "find" in query.lower():
            agents_involved.append("Research")

        if "analyze" in query.lower() or "compare" in query.lower():
            agents_involved.append("Analysis")

        if "memory" in query.lower() or "earlier" in query.lower():
            agents_involved.append("Memory")

        # Generate response based on query
        responses = {
            "neural network": "The main types of neural networks are:\n1. Feedforward Neural Networks\n2. Convolutional Neural Networks (CNN)\n3. Recurrent Neural Networks (RNN)\n4. Transformer Networks",
            "optimization": "Common optimization techniques:\n• Gradient Descent\n• Adam Optimizer\n• RMSProp\n• AdaGrad",
            "transformer": "Transformer architectures use attention mechanisms. They are computationally efficient for parallel processing but require significant memory.",
            "reinforcement": "Reinforcement learning involves agents learning through trial and error using rewards and punishments."
        }

        response = ""
        for key in responses:
            if key in query.lower():
                response = responses[key]
                break

        if not response:
            response = f"I've processed your query using {len(agents_involved)} agent(s): {', '.join(agents_involved)}. "
            response += "This is a simulated response from the multi-agent system."

        # Simulate processing time
        time.sleep(random.uniform(0.5, 1.5))

        # Calculate response time
        response_time = time.time() - start_time

        # Store in memory
        memory_item = {
            "id": len(self.memory) + 1,
            "query": query,
            "answer": response[:100] + "..." if len(response) > 100 else response,
            "timestamp": datetime.now().isoformat(),
            "agents": agents_involved
        }
        self.memory.append(memory_item)

        # Update stats
        self.stats["total_queries"] += 1
        self.stats["memory_items"] = len(self.memory)
        self.stats["avg_response_time"] = (self.stats["avg_response_time"] + response_time) / 2

        return {
            "success": True,
            "query": query,
            "answer": response,
            "agents": agents_involved,
            "response_time": round(response_time, 2),
            "timestamp": datetime.now().isoformat()
        }


# Create system instance
system = MockAgentSystem()


# Routes
@app.route('/')
def serve_frontend():
    """Serve frontend"""
    try:
        return send_from_directory('frontend', 'index.html')
    except:
        return "Frontend not found. Please ensure index.html is in frontend folder."


@app.route('/api/query', methods=['POST'])
def process_query():
    """Process user query"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()

        if not query:
            return jsonify({
                "success": False,
                "error": "Query cannot be empty"
            }), 400

        logger.info(f"Processing query: {query}")
        result = system.process_query(query)

        return jsonify(result)

    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/memory', methods=['GET'])
def get_memory():
    """Get memory items"""
    try:
        return jsonify({
            "success": True,
            "memory": system.memory[-10:],  # Last 10 items
            "count": len(system.memory)
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/agents', methods=['GET'])
def get_agents():
    """Get agent information"""
    agents = [
        {
            "id": 1,
            "name": "Coordinator",
            "type": "coordinator",
            "status": "active",
            "description": "Manages task delegation and coordination between agents."
        },
        {
            "id": 2,
            "name": "Research Agent",
            "type": "research",
            "status": "active",
            "description": "Simulates information retrieval and web searches."
        },
        {
            "id": 3,
            "name": "Analysis Agent",
            "type": "analysis",
            "status": "active",
            "description": "Performs comparisons, reasoning, and calculations."
        },
        {
            "id": 4,
            "name": "Memory Agent",
            "type": "memory",
            "status": "active",
            "description": "Manages long-term storage and retrieval."
        }
    ]

    return jsonify({
        "success": True,
        "agents": agents
    })


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        return jsonify({
            "success": True,
            "stats": system.stats
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Multi-Agent Chat System",
        "timestamp": datetime.now().isoformat()
    })


if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Multi-Agent Chat System Starting...")
    print("=" * 60)
    print("📂 Serving frontend from: frontend/index.html")
    print("🌐 Backend API running on: http://localhost:5000")
    print("📊 API Endpoints:")
    print("  • POST /api/query  - Process user queries")
    print("  • GET  /api/memory - Get memory items")
    print("  • GET  /api/agents - Get agent information")
    print("  • GET  /api/stats  - Get system statistics")
    print("  • GET  /health     - Health check")
    print("=" * 60)

    # Create frontend directory if it doesn't exist
    if not os.path.exists('frontend'):
        os.makedirs('frontend')

app.run(host='0.0.0.0', port=5000, debug=True)