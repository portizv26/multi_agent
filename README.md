# Mining Equipment Maintenance Multi-Agent System

A sophisticated AI-powered maintenance analysis chatbot for mining operations, designed to analyze sensor data from mining trucks and provide actionable maintenance insights through natural conversation.

## 🚀 Quick Start

### Option A: Docker (Recommended for macOS/Linux)

Docker provides an isolated environment and resolves Python threading issues on macOS.

#### 1. Install Docker Desktop

```bash
# macOS with Homebrew
brew install --cask docker

# After installation:
# - Open Docker Desktop from Applications
# - Wait for "Docker Desktop is running" status in menu bar
```

Verify installation:
```bash
docker --version
# Should show: Docker version 24.x.x or higher
```

#### 2. Setup Environment

```bash
# Navigate to project directory
cd multi_agent

# Create .env file from template
cp .env.template .env

# Edit .env and add your credentials:
# - OPENAI_API_KEY
# - BUCKET_NAME, ACCESS_KEY, SECRET_KEY (for S3)
```

#### 3. Build Docker Image

```bash
# Build the image (first time or after dependency changes)
docker build -t maintenance-agent .

# This will:
# - Use Python 3.12.10 in an isolated environment
# - Install all dependencies
# - Takes 2-5 minutes on first build
```

#### 4. Run the Application

```bash
# Run with data persistence (mounts local data/ folder)
docker run -p 8501:8501 \
  --env-file .env \
  maintenance-agent

# Access at: http://localhost:8501
```

#### 5. Docker Management Commands

**Check Running Containers:**
```bash
# List all running containers
docker ps

# List all containers (including stopped)
docker ps -a
```

**View Logs:**
```bash
# Real-time logs
docker logs -f <container_id>

# Last 100 lines
docker logs --tail 100 <container_id>
```

**Stop Application:**
```bash
# Stop specific container
docker stop <container_id>

# Or stop all running containers
docker stop $(docker ps -q)
```

**Clean Up Resources:**
```bash
# Remove stopped containers
docker rm $(docker ps -aq)

# Remove unused images
docker image prune -a

# Complete cleanup (removes everything)
docker system prune -a

# Remove specific image
docker rmi maintenance-agent
```

**Kill Port 8501 (if blocked):**
```bash
# Check what's using port 8501
lsof -i :8501

# Kill process on port 8501
kill -9 $(lsof -ti :8501)
```

**Rebuild After Code Changes:**
```bash
# Stop and remove old container
docker stop $(docker ps -q)
docker rm $(docker ps -aq)

# Rebuild image
docker build -t maintenance-agent .

# Run new version
docker run -p 8501:8501 \
  --env-file .env \
  maintenance-agent
```

**Quick Restart Command:**
```bash
# One-liner to clean and restart
docker stop $(docker ps -q) 2>/dev/null; \
docker rm $(docker ps -aq) 2>/dev/null; \
docker run -p 8501:8501 --env-file .env -v $(pwd)/data:/app/data maintenance-agent
```

### Option B: Local Python Environment

⚠️ **Note**: On macOS with Python 3.12+, you may encounter threading/mutex errors. Docker (Option A) is recommended.

#### 1. Setup Environment

```bash
# Create .env file
cp .env.template .env

# Edit .env and add your credentials
```

#### 2. Install Dependencies

```bash
# Create virtual environment (optional but recommended)
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### 3. Run Examples

```bash
# Streamlit Web Interface (with macOS fix)
OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES streamlit run app/streamlit_app.py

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
multi_agent/
├── main.py                          # MaintenanceChatbot class and entry point
├── chatbot_examples.py              # Interactive usage examples
├── data_manager.py                  # S3 data synchronization
├── utils.py                         # Shared utilities
├── tools.py                         # Data analysis and reporting tools
├── requirements.txt                 # Python dependencies
├── .env.template                    # Environment variables template
├── .env                             # Your credentials (not in git)
├── Dockerfile                       # Docker container definition
├── .dockerignore                    # Files to exclude from Docker build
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
  "web": ["streamlit", "watchdog"]
}
```

## 🐳 Docker Configuration

### Dockerfile
The project includes a production-ready Dockerfile:

```dockerfile
FROM python:3.12.10-slim           # Base image with Python 3.12.10
WORKDIR /app                       # Working directory
COPY requirements.txt .            # Copy dependencies first (better caching)
RUN pip install --no-cache-dir -r requirements.txt
COPY . .                           # Copy application code
RUN mkdir -p /app/data             # Create data directory
EXPOSE 8501                        # Expose Streamlit port
ENV PYTHONUNBUFFERED=1             # Enable real-time logging
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.address=0.0.0.0"]
```

### .dockerignore
Excludes unnecessary files from the Docker image:

```
.venv/                             # Virtual environments
.venv311/
__pycache__/                       # Python cache
*.pyc
.env                               # Credentials (use --env-file)
.git/                              # Git history
.gitignore
.DS_Store                          # macOS files
*.log                              # Log files
```

### Volume Mounting
The `-v $(pwd)/data:/app/data` flag mounts your local `data/` folder into the container:
- Data downloaded from S3 persists on your Mac
- Changes in container are reflected locally
- Data survives container restarts
- Easy to inspect downloaded files

## 🔒 Safety and Compliance

The system includes built-in safety considerations:
- All recommendations prioritize worker safety
- Compliance with mining industry standards  
- Clear risk assessment and prioritization
- Professional disclaimers in all outputs

## 🆘 Support and Troubleshooting

### Common Issues

#### Docker Issues

**1. TLS Handshake Timeout During Build**
```bash
# Restart Docker Desktop and try again
# Or use alternative build method
DOCKER_BUILDKIT=0 docker build -t maintenance-agent .
```

**2. Port 8501 Already in Use**
```bash
# Find and kill process using the port
lsof -i :8501
kill -9 $(lsof -ti :8501)

# Or use a different port
docker run -p 8502:8501 --env-file .env -v $(pwd)/data:/app/data maintenance-agent
```

**3. Container Exits Immediately**
```bash
# Check logs for errors
docker logs <container_id>

# Common causes:
# - Invalid .env file (missing or incorrect API keys)
# - S3 credentials issues
# - Port already in use
```

**4. Data Not Persisting**
```bash
# Ensure you're using volume mount
docker run -p 8501:8501 \
  --env-file .env \
  -v $(pwd)/data:/app/data \
  maintenance-agent

# Verify data directory exists
ls -la data/
```

**5. Can't Access Application**
```bash
# Check container is running
docker ps

# Check logs for startup errors
docker logs -f <container_id>

# Verify port mapping
docker ps | grep 8501
```

#### Python/Local Environment Issues

**1. Mutex Lock Error on macOS**
```bash
# Use Docker (recommended) or use environment variable
OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES streamlit run app/streamlit_app.py

# Or add to ~/.zshrc for permanent fix
echo 'export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES' >> ~/.zshrc
source ~/.zshrc
```

**2. Data Access Errors**
- Check S3 credentials in `.env`
- Verify bucket permissions
- Test with: `aws s3 ls s3://your-bucket-name`

**3. Missing Dependencies**
```bash
# Reinstall all requirements
pip install --upgrade pip
pip install -r requirements.txt

# Or rebuild Docker image
docker build --no-cache -t maintenance-agent .
```

**4. API Limits**
- Monitor OpenAI API usage at https://platform.openai.com/usage
- Check rate limits and quotas
- Verify API key is valid

**5. Report Generation Issues**
- Ensure reportlab is installed: `pip install reportlab`
- System falls back to text reports if PDF generation fails
- Check write permissions in `outputs/` directory

### Logging and Debugging

#### Docker Logs
```bash
# Real-time logs
docker logs -f <container_id>

# Save logs to file
docker logs <container_id> > debug.log 2>&1

# Filter logs
docker logs <container_id> 2>&1 | grep ERROR
```

#### Application Logs
- Trace information: `logs/agent_traces.jsonl`
- Console output: Workflow progress with agent icons (📋, 📊, 🔧, 📄)
- Generated files: `outputs/` directory
- Downloaded data: `data/` directory

#### Debug Mode
```python
# Add to your code for verbose output
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Performance Tips

**1. Docker Performance**
```bash
# Allocate more resources in Docker Desktop settings
# Recommended: 4GB RAM, 2 CPUs minimum

# Clean up unused resources periodically
docker system prune -a
```

**2. Data Loading**
```bash
# Data is cached locally after first download
# Force refresh with:
await chatbot.load_data(force_reload=True)
```

**3. Agent Response Time**
- Simple queries: 2-5 seconds
- Analysis with visualizations: 10-30 seconds
- Comprehensive reports: 30-60 seconds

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

## 🔖 Quick Reference Card

### Docker Commands Cheatsheet

| Task | Command |
|------|---------|
| **Build image** | `docker build -t maintenance-agent .` |
| **Run container** | `docker run -p 8501:8501 --env-file .env -v $(pwd)/data:/app/data maintenance-agent` |
| **List running** | `docker ps` |
| **List all** | `docker ps -a` |
| **View logs** | `docker logs -f <container_id>` |
| **Stop container** | `docker stop <container_id>` |
| **Remove container** | `docker rm <container_id>` |
| **Remove image** | `docker rmi maintenance-agent` |
| **Clean all** | `docker system prune -a` |
| **Check port** | `lsof -i :8501` |
| **Kill port** | `kill -9 $(lsof -ti :8501)` |
| **Quick restart** | `docker stop $(docker ps -q); docker rm $(docker ps -aq); docker run -p 8501:8501 --env-file .env -v $(pwd)/data:/app/data maintenance-agent` |

### Application URLs

- **Local**: http://localhost:8501
- **Network**: Check container logs for network URL
- **API Docs**: https://platform.openai.com/docs

### File Locations

- **Configuration**: `.env`
- **Data**: `data/` (alerts_data.parquet, alerts_detail.parquet)
- **Outputs**: `outputs/` (reports and visualizations)
- **Logs**: `logs/agent_traces.jsonl`

### Common Workflows

**First Time Setup:**
```bash
brew install --cask docker       # Install Docker
cp .env.template .env            # Create config
# Edit .env with your credentials
docker build -t maintenance-agent .
docker run -p 8501:8501 --env-file .env -v $(pwd)/data:/app/data maintenance-agent
```

**Daily Development:**
```bash
# Make code changes...
docker build -t maintenance-agent .
docker run -p 8501:8501 --env-file .env -v $(pwd)/data:/app/data maintenance-agent
```

**Troubleshooting:**
```bash
docker logs -f <container_id>    # Check logs
docker exec -it <container_id> /bin/bash  # Enter container
ls -la /app/data/                # Verify data
```

---

*Last Updated: October 2025*
