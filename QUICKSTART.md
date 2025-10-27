# Maintenance Chatbot - Quick Start Guide

## 🚀 Quick Start

### 1. Setup Environment

```bash
cd "c:\Users\patri\Coddi\Proyectos\AgentTest\4.try\multi_agent"

# Create .env file from template
cp .env.template .env

# Edit .env and add your credentials:
# - OPENAI_API_KEY
# - BUCKET_NAME, ACCESS_KEY, SECRET_KEY (for S3)
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Examples

```bash
# Interactive chatbot demo
python chatbot_examples.py

# Single question mode  
python main.py

# Web API mode
python flask_integration.py
```

## 💬 Chatbot Usage Patterns

### Pattern 1: Conversational Q&A

```python
from main import MaintenanceChatbot
import asyncio

async def main():
    bot = MaintenanceChatbot()
    await bot.initialize()
    await bot.load_data()
    
    # Natural conversation with context memory
    await bot.chat("How many alerts do we have?")
    await bot.chat("Which truck has the most?")  # Remembers context
    await bot.chat("What should we do about it?")

asyncio.run(main())
```

### Pattern 2: Web Application Integration

See `flask_integration.py` for complete REST API example:

```bash
# Start API server
python flask_integration.py

# API Endpoints:
# POST /api/chat - Send message
# GET /api/history - Get conversation history
# POST /api/clear - Clear conversation
# POST /api/load-data - Refresh data from S3
```

### Pattern 3: Custom Integration

```python
chatbot = MaintenanceChatbot()
await chatbot.initialize()

# Load data (only needs to be done once or when refreshing)
await chatbot.load_data()

# Chat with session memory
response = await chatbot.chat("Your question here")

# Get conversation history
history = await chatbot.get_conversation_history(limit=10)

# Clear and start fresh
await chatbot.clear_conversation()
```

## 🎯 Key Features

### Session Memory (OpenAIConversationsSession)
- Maintains context across conversation turns
- No need to manually track conversation history
- Natural follow-up questions work seamlessly

### Code Execution for Data Analysis
- **No hardcoded schemas**: Data Analyst writes custom Python code based on actual data structure
- **Flexible analysis**: Adapts to any data schema discovered
- **Full Python capabilities**: pandas, numpy, matplotlib, seaborn available
- **Schema discovery**: First analyzes data structure, then performs targeted analysis

### Adaptive Responses
- **Quick questions** → Brief, direct answers
- **Follow-ups** → Context-aware responses  
- **Analysis requests** → Custom code execution and detailed findings
- **Report requests** → Full PDF reports

### Smart Report Generation
- Reports only generated when:
  - Explicitly requested by user
  - Comprehensive analysis with multiple visualizations
  - Formal deliverable needed
- Simple Q&A doesn't trigger report generation

## 📝 Response Examples

```
User: "How many alerts?"
Bot: "We have 1,247 alerts across the fleet."

User: "Show critical ones"  # Remembers we're talking about alerts
Bot: "34 alerts are critical: 22 hydraulic, 8 engine, 4 electrical."

User: "Create a chart"  # Knows to chart the critical alerts
Bot: [Executes Python code to create visualization]
    "Created bar chart showing critical alerts by type. Saved as critical_alerts_by_type.png."

User: "Generate full report"  # Triggers comprehensive analysis
Bot: [Runs full workflow → Creates PDF report]
```

## 🔧 Customization Points

### Prompts
Edit files in `prompts/` to customize agent behavior:
- `head_maintenance_base.md` - Main orchestrator
- `planner_base.md` - Analysis planning
- `data_analyst_base.md` - **Code execution guidelines and best practices**
- `technical_expert_base.md` - Technical expertise
- `report_generator_base.md` - Report formatting

### Tools
Modify `tools.py` to:
- Adjust code execution timeout or environment
- Add new tools beyond code execution
- Modify report generation templates

### Agents
Update agent configurations in `maintenance_agents/` to change:
- Model selection (gpt-4.1, o4-mini, etc.)
- Temperature settings
- Tool assignments
- Model settings (parallel_tool_calls, etc.)

## 🐛 Common Issues

**Import Error for flask**: Flask is optional, only needed for web API mode
```bash
pip install flask flask-cors
```

**Data Not Loading**: Check S3 credentials in `.env` file

**Session Not Persisting**: Ensure you're reusing the same `MaintenanceChatbot()` instance across turns

**Agent Timeout**: Increase timeout parameter in `chat()` method for complex analysis