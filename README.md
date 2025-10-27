# Mining Equipment Maintenance Multi-Agent System

A sophisticated AI-powered maintenance analysis chatbot for mining operations, designed to analyze sensor data from mining trucks and provide actionable maintenance insights through natural conversation.

## System Overview

This system implements a **conversational multi-agent chatbot** with session memory, allowing natural back-and-forth interactions while maintaining context across the conversation.

### Key Features

✅ **Session Memory**: Maintains conversation context across multiple turns using `OpenAIConversationsSession`

✅ **Dynamic Code Execution**: Data Analyst has **two execution options** for maximum flexibility
   - **Local Execution** (`execute_python_code`): Fast, iterative analysis for exploration and simple tasks
   - **Cloud Execution** (`run_code_interpreter`): Complex multi-step analysis leveraging OpenAI Code Interpreter
   - No hardcoded schema assumptions - explores data structure first
   - Full access to pandas, numpy, matplotlib, seaborn
   - Adapts to any data structure in the parquet files
   - See [DUAL_CODE_EXECUTION.md](DUAL_CODE_EXECUTION.md) for details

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

**Interactive Chatbot Mode** (recommended):
```bash
python chatbot_examples.py
```

**Single Question Mode**:
```bash
python main.py
```

**Web API Mode** (Flask):
```bash
pip install flask flask-cors
python flask_integration.py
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

### 2. Embedded in Web Application

```python
# See flask_integration.py for complete example

# POST /api/chat
{
    "message": "What are the critical alerts?",
    "session_id": "user_123",
    "load_data": false
}

# Response
{
    "response": "We currently have 12 critical alerts...",
    "session_id": "user_123", 
    "success": true
}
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

```
4.try/multi_agent/
├── main.py                          # Main execution script
├── data_manager.py                  # S3 data synchronization
├── utils.py                         # Shared utilities
├── tools.py                         # Data analysis and reporting tools
├── requirements.txt                 # Python dependencies
├── .env.template                    # Environment variables template
├── maintenance_agents/              # Agent definitions
│   ├── config.py                    # Agent configuration and bundling
│   ├── head_maintenance.py          # Main orchestrator agent
│   ├── planner.py                   # Analysis planning agent
│   ├── data_analyst.py              # Data analysis specialist
│   ├── technical_expert.py          # Technical expertise agent
│   └── report_generator.py          # Report creation agent
├── prompts/                         # Agent instruction prompts
│   ├── head_maintenance_base.md
│   ├── planner_base.md
│   ├── data_analyst_base.md
│   ├── technical_expert_base.md
│   └── report_generator_base.md
├── data/                            # Local data storage (created automatically)
└── outputs/                         # Generated reports and visualizations
```

## Key Capabilities

### Code Execution for Data Analysis
- `execute_python_code(code, description)`: Execute custom Python code for data analysis
  - Full access to pandas, numpy, matplotlib, seaborn
  - Automatic environment setup with data and output paths
  - 60-second timeout for safety
  - No hardcoded schema assumptions - discovers data structure dynamically

### Report Generation Tools
- `create_maintenance_report()`: Professional PDF/text report generation

### Parallel Processing
- Data Analyst and Technical Expert can run simultaneously
- Optimized for efficiency and comprehensive analysis

## Customization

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

## Dependencies

- **Core**: agents framework, OpenAI API
- **Data**: pandas, numpy, boto3, requests
- **Visualization**: matplotlib, seaborn
- **Reporting**: reportlab (optional, falls back to text)
- **Configuration**: python-dotenv

## Additional Documentation

For more detailed information, see:

- **[QUICKSTART.md](QUICKSTART.md)** - Quick setup and usage guide
- **[DUAL_CODE_EXECUTION.md](DUAL_CODE_EXECUTION.md)** - Guide to local vs cloud code execution
- **[CODE_EXECUTION_EXAMPLE.md](CODE_EXECUTION_EXAMPLE.md)** - Detailed local execution examples
- **[CLEANUP_SUMMARY.md](CLEANUP_SUMMARY.md)** - History of code cleanup and refactoring
- **[CHANGES.md](CHANGES.md)** - Complete changelog of all modifications

## Safety and Compliance

The system includes built-in safety considerations:
- All recommendations prioritize worker safety
- Compliance with mining industry standards
- Clear risk assessment and prioritization
- Professional disclaimers in all outputs

## Support and Troubleshooting

### Common Issues

1. **Data Access Errors**: Check S3 credentials and bucket permissions
2. **Missing Dependencies**: Install all requirements with `pip install -r requirements.txt`
3. **API Limits**: Monitor OpenAI API usage and rate limits
4. **Report Generation**: Install reportlab for PDF reports, system falls back to text

### Logging and Debugging

- Trace information is exported to `outputs/trace.json`
- Console output provides workflow progress updates
- Error messages include specific guidance for resolution
