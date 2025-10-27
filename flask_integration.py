"""
Example Flask application embedding the Maintenance Chatbot.

This demonstrates how to integrate the chatbot into a web application
with REST API endpoints for chat interaction.

Install required packages:
    pip install flask flask-cors
    
Run the application:
    python flask_integration.py
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import asyncio
from main import MaintenanceChatbot
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Global chatbot instance (in production, use session-based instances)
chatbot_instances = {}


def get_or_create_chatbot(session_id: str) -> MaintenanceChatbot:
    """Get existing chatbot for session or create new one."""
    if session_id not in chatbot_instances:
        chatbot_instances[session_id] = MaintenanceChatbot()
    return chatbot_instances[session_id]


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'Maintenance Chatbot API'
    })


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Main chat endpoint.
    
    Request body:
    {
        "message": "What are the current alerts?",
        "session_id": "user_123",  # optional, defaults to 'default'
        "load_data": true  # optional, whether to load/refresh data
    }
    
    Response:
    {
        "response": "Based on current data...",
        "session_id": "user_123",
        "success": true
    }
    """
    try:
        data = request.get_json()
        message = data.get('message')
        session_id = data.get('session_id', 'default')
        load_data = data.get('load_data', False)
        
        if not message:
            return jsonify({
                'error': 'Message is required',
                'success': False
            }), 400
        
        # Get or create chatbot for this session
        chatbot = get_or_create_chatbot(session_id)
        
        # Run async initialization and chat
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        async def process_message():
            # Initialize if needed
            if not chatbot.bundle:
                await chatbot.initialize()
            
            # Load data if requested
            if load_data:
                await chatbot.load_data(force_reload=True)
            
            # Process the message
            response = await chatbot.chat(message, max_turns=20, timeout=300)
            return response
        
        response = loop.run_until_complete(process_message())
        loop.close()
        
        return jsonify({
            'response': response,
            'session_id': session_id,
            'success': True
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """
    Get conversation history for a session.
    
    Query parameters:
    - session_id: Session identifier (default: 'default')
    - limit: Number of recent messages to retrieve (optional)
    
    Response:
    {
        "history": [...],
        "count": 10,
        "success": true
    }
    """
    try:
        session_id = request.args.get('session_id', 'default')
        limit = request.args.get('limit', type=int)
        
        if session_id not in chatbot_instances:
            return jsonify({
                'history': [],
                'count': 0,
                'success': True
            })
        
        chatbot = chatbot_instances[session_id]
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        history = loop.run_until_complete(chatbot.get_conversation_history(limit=limit))
        loop.close()
        
        return jsonify({
            'history': history,
            'count': len(history),
            'success': True
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 500


@app.route('/api/clear', methods=['POST'])
def clear_conversation():
    """
    Clear conversation history for a session.
    
    Request body:
    {
        "session_id": "user_123"
    }
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id', 'default')
        
        if session_id in chatbot_instances:
            chatbot = chatbot_instances[session_id]
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(chatbot.clear_conversation())
            loop.close()
        
        return jsonify({
            'message': 'Conversation cleared',
            'session_id': session_id,
            'success': True
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 500


@app.route('/api/load-data', methods=['POST'])
def load_data():
    """
    Load/refresh data from S3.
    
    Request body:
    {
        "session_id": "user_123"
    }
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id', 'default')
        
        chatbot = get_or_create_chatbot(session_id)
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        async def load():
            if not chatbot.bundle:
                await chatbot.initialize()
            return await chatbot.load_data(force_reload=True)
        
        success = loop.run_until_complete(load())
        loop.close()
        
        return jsonify({
            'message': 'Data loaded successfully' if success else 'Failed to load data',
            'success': success
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 500


if __name__ == '__main__':
    print("🚀 Starting Maintenance Chatbot API...")
    print("📝 API Endpoints:")
    print("   POST /api/chat - Send a message")
    print("   GET  /api/history - Get conversation history")
    print("   POST /api/clear - Clear conversation")
    print("   POST /api/load-data - Load/refresh data from S3")
    print("   GET  /api/health - Health check")
    print("\n🔗 Server running on http://localhost:5000")
    
    app.run(debug=True, port=5000)