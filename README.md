# Mining Equipment Maintenance Multi-Agent System

A sophisticated AI-powered maintenance analysis chatbot for mining operations, designed to analyze sensor data from mining trucks and provide actionable maintenance insights through natural conversation.

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Navigate to project directory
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
# Streamlit Web Interface (Recommended)
streamlit run app/streamlit_app.py

# Interactive chatbot demo (CLI)
python chatbot_examples.py

# Single question mode  
python main.py

# Run tests
python -m pytest tests/
```

## System Overview

This system implements a **conversational multi-agent chatbot** with session memory, allowing natural back-and-forth interactions while maintaining context across the conversation.

### Key Features

✅ **Session Memory**: Maintains conversation context across multiple turns using `OpenAIConversationsSession`

✅ **Dual Code Execution**: Data Analyst has **two execution options** for maximum flexibility
   - **Local Execution** (`execute_python_code`): Fast, iterative analysis for exploration and simple tasks
   - **Cloud Execution** (`run_code_interpreter`): Complex multi-step analysis leveraging OpenAI Code Interpreter
   - No hardcoded schema assumptions - explores data structure first
   - Full access to pandas, numpy, matplotlib, seaborn
   - Adapts to any data structure in the parquet files

✅ **Adaptive Responses**: Responds appropriately to different request types:
   - Quick factual questions → Concise answers
   - Follow-up questions → Context-aware responses
   - Analysis requests → Custom code execution with findings
   - Comprehensive analysis → Detailed reports with visualizations
   - Corrections/refinements → Targeted adjustments

✅ **Smart Report Generation**: Only creates formal PDF reports when explicitly requested or when providing comprehensive analysis
✅ **Data Synchronization**: Automatically pulls latest data from S3 before analysis
✅ **Professional Visualizations**: Creates charts and graphs using matplotlib/seaborn
✅ **Parallel Processing**: Runs Data Analyst and Technical Expert simultaneously when appropriate

### Architecture Components

1. **Data Manager**: Handles S3 data synchronization and local data management
2. **Head of Maintenance**: Main orchestrator that coordinates all analysis activities
3. **Planner Agent**: Creates comprehensive analysis plans based on user questions
4. **Data Analyst Agent**: Performs statistical analysis and creates visualizations
5. **Technical Expert Agent**: Provides technical expertise on equipment condition
6. **Report Generator Agent**: Creates professional maintenance reports

## 💬 Usage Patterns

### Basic Chatbot Usage

```python
from main import MaintenanceChatbot
import asyncio

async def main():
    # Create chatbot instance
    bot = MaintenanceChatbot()
    await bot.initialize()
    await bot.load_data()  # Pulls from S3
    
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

### Streamlit Web Interface

```bash
# Launch the web interface
streamlit run app/streamlit_app.py

# Access in browser at http://localhost:8501
# - Click "Initialize System" in sidebar
# - Click "Load Data from S3"
# - Start chatting with the maintenance assistant
```

### Data Flow

```
S3 Bucket (alerts_data.parquet, alerts_detail.parquet)
    ↓
Data Manager (pulls latest data)
    ↓
Head of Maintenance (orchestrates analysis)
    ↓
Planner → Data Analyst + Technical Expert (parallel)
    ↓
Report Generator (creates PDF/text reports)
```

## Setup Instructions

### 1. Environment Setup

1. Copy `.env.template` to `.env`:
   ```bash
   cp .env.template .env
   ```

2. Fill in your credentials in `.env`:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   BUCKET_NAME=your_s3_bucket_name
   ACCESS_KEY=your_aws_access_key
   SECRET_KEY=your_aws_secret_key
   ```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Data Preparation

Ensure your S3 bucket contains:
- `alerts_data.parquet`: General alert information (timestamps, types, equipment IDs, severity)
- `alerts_detail.parquet`: Detailed sensor readings for each alert

### 4. Run the System

**Streamlit Web Interface** (recommended):
```bash
streamlit run app/streamlit_app.py
```

**Interactive Chatbot Mode**:
```bash
python chatbot_examples.py
```

**Single Question Mode**:
```bash
python main.py
```

## Usage Patterns

### 1. Simple Conversational Usage

```python
from main import MaintenanceChatbot
import asyncio

async def main():
    chatbot = MaintenanceChatbot()
    await chatbot.initialize()
    await chatbot.load_data()
    
    # Turn 1
    response = await chatbot.chat("How many alerts do we have?")
    print(response)
    
    # Turn 2 - builds on previous context
    response = await chatbot.chat("Which truck has the most?")
    print(response)
    
    # Turn 3 - request visualization
    response = await chatbot.chat("Show me a chart of that")
    print(response)

asyncio.run(main())
```

### 2. Streamlit Web Interface

```bash
# Launch the app
streamlit run app/streamlit_app.py

# The interface provides:
# - One-click system initialization
# - S3 data loading
# - Chat interface with memory
# - Real-time visualization display
# - Generated file downloads
```

### 3. Managing Conversation Sessions

```python
# Get conversation history
history = await chatbot.get_conversation_history(limit=10)

# Clear conversation to start fresh
await chatbot.clear_conversation()

# Reload data from S3
await chatbot.load_data(force_reload=True)
```

## Response Behavior

The chatbot adapts its response style based on the request type:

### Quick Questions
```
User: "How many total alerts?"
Bot: "We have 1,247 total alerts across the fleet, with 68% hydraulic-related."
```

### Follow-up Questions  
```
User: "What about critical ones?"
Bot: "Of those, 34 are critical severity requiring immediate attention - 22 hydraulic, 8 engine, and 4 electrical."
```

### Visualization Requests
```
User: "Show me a chart of alert types"
Bot: "I've created a bar chart showing alert distribution. Top three: hydraulic pressure (342), engine temp (198), brake wear (156). Chart saved as chart_a3f4b2c1.png."
```

### Comprehensive Analysis
```
User: "Generate a full maintenance report for this month"
Bot: [Runs full analysis with Planner → Parallel specialists → Creates PDF report]
"I've completed a comprehensive analysis. Key findings: [summary]. The detailed report has been saved as maintenance_report_20251024_143022.pdf with all visualizations and recommendations."
```

## 📁 Project Structure

```
4.try/multi_agent/
├── main.py                          # MaintenanceChatbot class and entry point
├── chatbot_examples.py              # Interactive usage examples
├── data_manager.py                  # S3 data synchronization
├── utils.py                         # Shared utilities
├── tools.py                         # Data analysis and reporting tools
├── requirements.txt                 # Python dependencies
├── .env.template                    # Environment variables template
├── app/                             # Streamlit web interface
│   ├── streamlit_app.py            # Main web application
│   ├── __init__.py                 # Package initialization
│   ├── README.md                   # App-specific documentation
│   └── .streamlit/                 # Streamlit configuration
│       └── config.toml             # Theme and server settings
├── tests/                           # Test suite
│   ├── test_system.py              # Core system tests
│   ├── test_enhanced_system.py     # Enhanced functionality tests
│   └── test_report_generation.py   # Report generation tests
├── maintenance_agents/              # Agent definitions
│   ├── config.py                    # Agent configuration and bundling
│   ├── head_maintenance.py          # Main orchestrator agent
│   ├── planner.py                   # Analysis planning agent
│   ├── data_analyst.py              # Data analysis specialist
│   ├── technical_expert.py          # Technical expertise agent
│   ├── translator.py                # Translation capabilities
│   └── report_generator.py          # Report creation agent
├── prompts/                         # Agent instruction prompts
│   ├── head_maintenance_base.md
│   ├── planner_base.md
│   ├── data_analyst_base.md
│   ├── technical_expert_base.md
│   ├── translator_base.md
│   ├── report_generator_base.md
│   └── code_interpreter.md
├── data/                            # Local data storage (created automatically)
├── logs/                            # Agent execution traces
│   └── agent_traces.jsonl
└── outputs/                         # Generated reports and visualizations
```

## 🔧 Key Capabilities

### Dual Code Execution System

The Data Analyst agent has **two tools** for executing Python code:

#### 1. `execute_python_code` - Local Execution
- **Purpose**: Fast, iterative analysis for exploration and simple tasks
- **Characteristics**: Runs locally, 60-second timeout, immediate results
- **Best For**: Data exploration, quick aggregations, simple visualizations

#### 2. `run_code_interpreter` - Cloud Execution (OpenAI)
- **Purpose**: Complex, multi-step analysis leveraging OpenAI's code generation
- **Characteristics**: Runs in OpenAI's cloud environment, comprehensive analysis
- **Best For**: Advanced machine learning, complex visualizations, iterative problem-solving

### Smart Response System

The chatbot adapts its behavior based on request type:

- **Quick Questions** → Brief, direct answers
- **Follow-up Questions** → Context-aware responses using session memory
- **Analysis Requests** → Custom code execution with findings
- **Comprehensive Requests** → Full multi-agent analysis with PDF reports

### Agent Output Visibility

Each agent provides distinctive output with icons for easy tracking:

```
📋 Planner Agent Starting...
📊 Data Analyst Agent Starting...
🔧 Technical Expert Agent Starting...
📄 Report Generator Agent Starting...
👷 Head Maintenance coordinating...
```

## 📊 Data Schema

The system works with two main data sources:

### alerts_data.parquet (9 columns)
- AlertID, Unit, Trigger, Context, Engineer, Technician, Fecha, System, SubSystem

### alerts_detail.parquet (7 columns)  
- AlertID, Unit, Trigger, Variable, Tipo, ValorTendencia, Fecha

## 🧪 Testing

Run the test suite to verify system functionality:

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test files
python tests/test_system.py
python tests/test_enhanced_system.py
python tests/test_report_generation.py
```

### Test Coverage

- **System Tests**: Basic chatbot initialization and session memory
- **Enhanced Tests**: Visualization capabilities and translation features
- **Report Tests**: PDF generation and concise reporting functionality

## 🔄 Recent Enhancements

### Code Cleanup (Completed)
- ❌ **Removed hardcoded data analysis tools** with schema assumptions
- ✅ **Added flexible code execution** that adapts to any data structure
- ✅ **Improved agent coordination** with better output visibility

### Data Schema Documentation
- ✅ **Added comprehensive schema docs** to agent prompts
- ✅ **Improved data context** for better analysis accuracy

### Agent Output Visibility
- ✅ **Added console output** with distinctive agent icons
- ✅ **Better workflow tracking** for debugging and monitoring

## 🛠️ Customization

### Adding New Capabilities
1. **Add new tools** to `tools.py` (e.g., additional execution environments, data sources)
2. **Register tools** with appropriate agents in agent configuration files
3. **Update prompts** to guide tool usage and best practices

### Modifying Agent Behavior
1. Edit prompt files in `prompts/` directory
   - `data_analyst_base.md` - Code execution guidelines and examples
   - `head_maintenance_base.md` - Orchestration and response styles
   - Others as needed
2. Adjust agent configurations in `maintenance_agents/` files
3. Modify tool assignments and model settings

### Extending Data Sources
1. Update `data_manager.py` to handle new data formats
2. Modify tools to work with additional data sources
3. Update agent prompts to incorporate new data types

## 📋 Agent Tools Reference

### Planner Agent
- **Role**: Creates comprehensive analysis plans
- **Tools**: None (reasoning only)
- **Capabilities**: Breaks down complex requests, prioritizes tasks

### Data Analyst Agent  
- **Role**: Statistical analysis and visualizations
- **Tools**: `execute_python_code`, `run_code_interpreter`, `get_data_info`
- **Pre-imported Libraries**: pandas, numpy, matplotlib, seaborn

### Technical Expert Agent
- **Role**: Equipment expertise and maintenance recommendations
- **Tools**: `execute_python_code`, `get_data_info`
- **Specialization**: Equipment condition assessment, safety protocols

### Report Generator Agent
- **Role**: Professional report creation
- **Tools**: `create_maintenance_report`
- **Output**: PDF reports with executive summaries, findings, recommendations

### Translator Agent
- **Role**: Multi-language support
- **Tools**: Translation capabilities for international operations

## 📦 Dependencies

```json
{
  "core": ["agents-framework", "openai"],
  "data": ["pandas", "numpy", "boto3", "requests"],
  "visualization": ["matplotlib", "seaborn"], 
  "reporting": ["reportlab"],
  "configuration": ["python-dotenv"],
  "web": ["streamlit"]
}
```

## 🔒 Safety and Compliance

The system includes built-in safety considerations:
- All recommendations prioritize worker safety
- Compliance with mining industry standards  
- Clear risk assessment and prioritization
- Professional disclaimers in all outputs

## 🆘 Support and Troubleshooting

### Common Issues

1. **Data Access Errors**: Check S3 credentials and bucket permissions
2. **Missing Dependencies**: Install all requirements with `pip install -r requirements.txt`
3. **API Limits**: Monitor OpenAI API usage and rate limits
4. **Report Generation**: Install reportlab for PDF reports, system falls back to text

### Logging and Debugging

- Trace information is exported to `logs/agent_traces.jsonl`
- Console output provides workflow progress updates
- Error messages include specific guidance for resolution

## 📚 Development History

This system has evolved through several iterations:

1. **Initial Implementation**: Basic multi-agent architecture
2. **Code Cleanup**: Removed hardcoded analysis tools, added flexible execution
3. **Enhanced Capabilities**: Added dual execution modes and improved visualizations
4. **Session Memory**: Implemented conversational context across turns
5. **Testing Structure**: Organized comprehensive test suite

---

## License

This project is part of a mining operations maintenance system. For licensing and usage rights, please contact the project maintainers.

## Contributing

To contribute to this project:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request with detailed description

---

*Last Updated: October 2025*
