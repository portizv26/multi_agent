# 🔧 Maintenance Multi-Agent Chatbot System

## What Changed from Your Original Request

### ✅ Implemented Features

1. **Removed MCP Server Dependencies**
   - No more `AsyncExitStack` or MCP server connection logic
   - Cleaner, simpler architecture

2. **Added Session Memory (OpenAIConversationsSession)**
   - Maintains conversation context across turns
   - Natural follow-up questions work seamlessly
   - Conversation history accessible via `get_conversation_history()`

3. **Code Execution for Data Analysis (No Hardcoded Schemas!)**
   - **Dynamic analysis**: Data Analyst writes custom Python code based on discovered data structure
   - **No assumptions**: First explores the actual data schema, then performs targeted analysis
   - **Full flexibility**: Can handle any data structure in the parquet files
   - **execute_python_code tool**: Runs pandas, numpy, matplotlib, seaborn code in isolated environment
   - **User-driven**: Analyst creates visualizations and analysis based on specific user requests

4. **Adaptive Response System**
   - Simple questions → Brief answers (no PDF generation)
   - Follow-ups → Context-aware responses building on previous turns
   - Analysis requests → Custom code execution with findings
   - Comprehensive requests → Full analysis with PDF reports
   - The system intelligently decides when to generate formal reports

5. **Chatbot-Ready Architecture**
   - `MaintenanceChatbot` class for easy integration
   - `chat()` method for conversational interaction
   - Session management (clear, history, etc.)
   - Ready for web embedding (Flask example included)

### 📁 Project Structure

```
4.try/multi_agent/
├── main.py                    # MaintenanceChatbot class
├── chatbot_examples.py        # 7 usage examples
├── flask_integration.py       # REST API example
├── test_system.py             # System verification tests
├── QUICKSTART.md              # Quick start guide
├── README.md                  # Full documentation
├── data_manager.py            # S3 data sync (your code)
├── utils.py                   # Shared utilities
├── tools.py                   # Data analysis & reporting tools
├── requirements.txt           # Dependencies
├── .env.template              # Environment variables template
├── maintenance_agents/        # Agent definitions
│   ├── config.py
│   ├── head_maintenance.py    # Main orchestrator
│   ├── planner.py
│   ├── data_analyst.py
│   ├── technical_expert.py
│   └── report_generator.py
└── prompts/                   # Agent instructions (customize!)
    ├── head_maintenance_base.md   # Updated for chatbot mode!
    ├── planner_base.md
    ├── data_analyst_base.md
    ├── technical_expert_base.md
    └── report_generator_base.md
```

## 🚀 How to Use

### Basic Chatbot Usage

```python
from main import MaintenanceChatbot
import asyncio

async def main():
    # Create chatbot instance
    bot = MaintenanceChatbot()
    await bot.initialize()
    await bot.load_data()  # Pulls from S3 using your code
    
    # Conversational interaction with memory
    await bot.chat("How many alerts do we have?")
    await bot.chat("Which truck has the most?")  # Remembers context!
    await bot.chat("Create a chart of that")
    
    # Get conversation history
    history = await bot.get_conversation_history()
    print(f"Total messages: {len(history)}")
    
    # Clear and start fresh
    await bot.clear_conversation()

asyncio.run(main())
```

### Web API Usage (Flask)

```bash
python flask_integration.py

# POST /api/chat
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How many alerts?", "session_id": "user_123"}'
```

## 🎯 Key Differences from Original Finance Example

| Finance Example | Maintenance Chatbot |
|----------------|---------------------|
| MCP servers for market data | Direct S3 data loading |
| Hardcoded data analysis tools | **Dynamic Python code execution** |
| Fixed schema assumptions | **Schema discovery on first use** |
| Always generates PDF report | Adaptive - only when needed |
| Single-shot analysis | Conversational with memory |
| Portfolio agents | Maintenance agents |
| Investment recommendations | Maintenance recommendations |

## 🔄 Workflow Comparison

### Finance Example (2.try)
```
Question → Load agents → MCP connect → Run specialists → Generate PDF → Done
```

### Maintenance Chatbot (4.try)
```
Initialize (once) → Load data (once or on-demand) → Continuous conversation loop:
  
  User message → Agent decides approach:
    ├─ Simple Q&A → Direct answer
    ├─ Data analysis → Execute custom Python code → Return insights
    ├─ Visualization → Execute code to create charts → Save & describe
    └─ Comprehensive → Full workflow → PDF report
  
  Memory stored → Repeat with context
```

## 💡 Examples of Adaptive Responses

**Quick Question:**
```
User: "How many total alerts?"
Bot: "1,247 alerts across the fleet, 68% hydraulic-related."
```
*No code execution, no PDF - direct answer from general knowledge or context*

**Data Analysis Request:**
```
User: "What are the most common alert types?"
Bot: [Executes Python code to load data and analyze]
    "I've analyzed the data. Top 3 alert types:
    - Hydraulic pressure: 342 alerts (27%)
    - Engine temperature: 198 alerts (16%)  
    - Brake wear: 156 alerts (12%)"
```
*Custom code written and executed based on actual data schema*

**Visualization:**
```
User: "Show me a chart"
Bot: [Executes Python code to create matplotlib visualization]
    "Created bar chart showing alert distribution by type. 
    Chart saved as alert_types_distribution.png in outputs folder."
```
*Code generates chart dynamically, no PDF generated*

**Comprehensive Analysis:**
```
User: "Generate full maintenance report for executives"
Bot: [Invokes Planner → Data Analyst writes & executes analysis code → 
     Technical Expert provides context → Report Generator creates PDF]
    "Comprehensive analysis complete. Key findings: [summary]. 
    Report saved as maintenance_report_20251024.pdf with all visualizations."
```
*Full workflow triggered, formal PDF generated*

## 🧪 Testing

```bash
# Verify system is working
python test_system.py

# Run examples
python chatbot_examples.py

# Test single interaction
python main.py
```

## 🎨 Customization

### Change Agent Behavior
Edit prompt files in `prompts/` - especially:
- `head_maintenance_base.md` - Controls response style and workflow
- `data_analyst_base.md` - Data analysis approach
- `technical_expert_base.md` - Technical recommendations

### Add New Analysis Tools
Edit `tools.py` to add new function_tools for data analysis or reporting.

### Change Models
Edit agent files in `maintenance_agents/` to change model selection:
```python
model="gpt-4.1"  # or "o4-mini" for reasoning, etc.
```

## 📚 Documentation

- **QUICKSTART.md** - Quick setup and usage patterns
- **README.md** - Comprehensive documentation
- **chatbot_examples.py** - 7 different usage examples
- **flask_integration.py** - Web API integration example

## ✅ Next Steps

1. Copy `.env.template` to `.env` and add credentials
2. Run `pip install -r requirements.txt`
3. Run `python test_system.py` to verify setup
4. Try `python chatbot_examples.py` to see it in action
5. Customize prompts in `prompts/` for your specific use case

The system is ready to be embedded in your chatbot application with full conversation memory and adaptive response behavior!