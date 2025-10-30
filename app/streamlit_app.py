"""
Streamlit Web Interface for Mining Equipment Maintenance Multi-Agent System

A professional chatbot interface that allows users to interact with the 
maintenance analysis system through an intuitive web UI.
"""

import streamlit as st
import asyncio
import sys
import os
from pathlib import Path
from datetime import datetime
import base64

# Add parent directory to path to import main module
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import MaintenanceChatbot


# Page configuration
st.set_page_config(
    page_title="Mining Maintenance Assistant",
    page_icon="⛏️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f4788;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background-color: #f5f5f5;
        border-left: 4px solid #4caf50;
    }
    .stButton>button {
        width: 100%;
    }
    .info-box {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        border-radius: 0.5rem;
        padding: 1rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if 'chatbot' not in st.session_state:
        st.session_state.chatbot = None
    if 'initialized' not in st.session_state:
        st.session_state.initialized = False
    if 'data_loaded' not in st.session_state:
        st.session_state.data_loaded = False
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'processing' not in st.session_state:
        st.session_state.processing = False
    if 'session_id' not in st.session_state:
        # Get Streamlit's internal session ID
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        ctx = get_script_run_ctx()
        st.session_state.session_id = ctx.session_id if ctx else "default"


async def init_chatbot():
    """Initialize the chatbot instance"""
    if st.session_state.chatbot is None:
        # Create chatbot with session-specific ID
        st.session_state.chatbot = MaintenanceChatbot(session_id=st.session_state.session_id)
    
    if not st.session_state.initialized:
        with st.spinner("🔧 Initializing maintenance assistant..."):
            await st.session_state.chatbot.initialize()
            st.session_state.initialized = True


async def load_data():
    """Load data from S3"""
    if not st.session_state.data_loaded:
        with st.spinner("📊 Loading latest data from S3..."):
            await st.session_state.chatbot.load_data()
            st.session_state.data_loaded = True


def add_user_message(user_input: str):
    """Add user message to chat history immediately"""
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_input,
        "timestamp": datetime.now()
    })


async def get_assistant_response(user_input: str):
    """Get response from chatbot and add to history"""
    # Get response from chatbot
    response = await st.session_state.chatbot.chat(user_input)
    
    # Add assistant response to history
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": response,
        "timestamp": datetime.now()
    })
    
    st.session_state.processing = False


def display_chat_history():
    """Display the chat history"""
    for message in st.session_state.chat_history:
        role = message["role"]
        content = message["content"]
        timestamp = message["timestamp"].strftime("%H:%M:%S")
        
        if role == "user":
            st.markdown(f"""
            <div class="chat-message user-message">
                <strong>👤 You</strong> <span style="color: #999; font-size: 0.8rem;">({timestamp})</span><br>
                {content}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="chat-message assistant-message">
                <strong>🤖 Assistant</strong> <span style="color: #999; font-size: 0.8rem;">({timestamp})</span><br>
                {content}
            </div>
            """, unsafe_allow_html=True)


def display_generated_files():
    """Display links to generated reports and charts"""
    # Use session-specific output directory
    outputs_dir = Path(__file__).parent.parent / "outputs" / st.session_state.session_id
    if outputs_dir.exists():
        files = list(outputs_dir.glob("*"))
        if files:
            st.sidebar.markdown("### 📁 Generated Files")
            for file in sorted(files, key=lambda x: x.stat().st_mtime, reverse=True)[:10]:
                # Get file size
                size = file.stat().st_size
                size_str = f"{size / 1024:.1f} KB" if size < 1024 * 1024 else f"{size / (1024*1024):.1f} MB"
                
                # Display file info
                file_type = "📊" if file.suffix == ".png" else "📄"
                st.sidebar.markdown(f"{file_type} `{file.name}` ({size_str})")
                
                # Display images inline
                if file.suffix in [".png", ".jpg", ".jpeg"]:
                    with st.sidebar.expander("View Image"):
                        st.image(str(file))


def main():
    """Main Streamlit application"""
    initialize_session_state()
    
    # Header
    st.markdown('<div class="main-header">⛏️ Mining Maintenance Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">AI-Powered Equipment Analysis & Maintenance Insights</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### ⚙️ System Controls")
        
        # Initialize button
        if not st.session_state.initialized:
            if st.button("🚀 Initialize System", type="primary"):
                asyncio.run(init_chatbot())
                st.success("✅ System initialized!")
                st.rerun()
        else:
            st.success("✅ System Ready")
        
        # Load data button
        if st.session_state.initialized and not st.session_state.data_loaded:
            if st.button("📊 Load Data from S3", type="primary"):
                asyncio.run(load_data())
                st.success("✅ Data loaded!")
                st.rerun()
        elif st.session_state.data_loaded:
            st.success("✅ Data Loaded")
            if st.button("🔄 Reload Data"):
                st.session_state.data_loaded = False
                asyncio.run(load_data())
                st.success("✅ Data reloaded!")
                st.rerun()
        
        st.markdown("---")
        
        # Clear conversation button
        if st.session_state.chat_history:
            if st.button("🗑️ Clear Conversation"):
                if st.session_state.chatbot:
                    asyncio.run(st.session_state.chatbot.clear_conversation())
                st.session_state.chat_history = []
                st.rerun()
        
        # Show conversation stats
        if st.session_state.chat_history:
            st.markdown("### 💬 Session Stats")
            user_messages = sum(1 for m in st.session_state.chat_history if m["role"] == "user")
            st.metric("Messages Sent", user_messages)
            st.metric("Responses Received", len(st.session_state.chat_history) - user_messages)
        
        st.markdown("---")
        
        # Display generated files
        display_generated_files()
        
        st.markdown("---")
        
        # Quick tips
        st.markdown("### 💡 Quick Tips")
        st.markdown("""
        **Example Questions:**
        - How many alerts do we have?
        - Show me critical hydraulic alerts
        - Which truck has the most issues?
        - Create a chart of alert trends
        - Generate a maintenance report
        - What's the condition of Unit 203?
        """)
        
        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.markdown("""
        This AI assistant analyzes sensor data from mining equipment 
        and provides actionable maintenance insights through natural conversation.
        
        **Features:**
        - 📊 Real-time data analysis
        - 📈 Custom visualizations
        - 📄 PDF report generation
        - 🔧 Technical recommendations
        - 💬 Conversational memory
        """)
    
    # Main chat interface
    if not st.session_state.initialized:
        st.markdown("""
        <div class="info-box">
            <strong>👋 Welcome!</strong><br>
            Please click the <strong>"Initialize System"</strong> button in the sidebar to get started.
        </div>
        """, unsafe_allow_html=True)
    elif not st.session_state.data_loaded:
        st.markdown("""
        <div class="info-box">
            <strong>📊 Ready to Load Data</strong><br>
            Click the <strong>"Load Data from S3"</strong> button in the sidebar to fetch the latest maintenance data.
        </div>
        """, unsafe_allow_html=True)
    else:
        # Display chat history
        display_chat_history()
        
        # Chat input
        st.markdown("---")
        
        # Use form to handle enter key submission
        with st.form(key="chat_form", clear_on_submit=True):
            col1, col2 = st.columns([5, 1])
            with col1:
                user_input = st.text_input(
                    "Your question:",
                    placeholder="Ask me anything about equipment maintenance...",
                    label_visibility="collapsed",
                    disabled=st.session_state.processing
                )
            with col2:
                submit_button = st.form_submit_button(
                    "Send 📤",
                    disabled=st.session_state.processing,
                    type="primary"
                )
        
        if submit_button and user_input:
            # Add user message immediately
            add_user_message(user_input)
            st.session_state.processing = True
            st.rerun()
        
        # Get assistant response if processing
        if st.session_state.processing:
            with st.spinner("🤖 Processing your request..."):
                # Get the last user message
                last_user_msg = None
                for msg in reversed(st.session_state.chat_history):
                    if msg["role"] == "user":
                        last_user_msg = msg["content"]
                        break
                
                if last_user_msg:
                    asyncio.run(get_assistant_response(last_user_msg))
                    st.rerun()


if __name__ == "__main__":
    main()
