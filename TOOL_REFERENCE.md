# Quick Reference: Agent Tools & Capabilities

## 📋 Planner Agent
**Role:** Creates comprehensive analysis plans

**Tools:** None (reasoning only)

**Capabilities:**
- Breaks down complex requests into actionable steps
- Prioritizes analysis tasks
- Provides structured guidance for other agents

---

## 📊 Data Analyst Agent
**Role:** Performs statistical analysis and creates visualizations

**Tools:** 3 total

### 1. `execute_python_code(code, description)`
**Type:** Local execution  
**Timeout:** 60 seconds  
**Use for:** Quick analysis, exploration, simple visualizations

**Pre-imported Libraries:**
- pandas (pd)
- numpy (np)
- matplotlib.pyplot (plt)
- seaborn (sns)

**Example:**
```python
execute_python_code(
    code="""
import pandas as pd
alerts_df = pd.read_parquet("data/alerts_data.parquet")
print(f"Total alerts: {len(alerts_df)}")
print(alerts_df['System'].value_counts().head())
""",
    description="Quick alert overview"
)
```

### 2. `run_code_interpreter(request, input_files)`
**Type:** Cloud execution (OpenAI)  
**Timeout:** None  
**Use for:** Complex multi-step analysis, advanced visualizations

**Requirements:**
- Files must be in `outputs/` directory as CSV
- Must provide list of input file paths
- Request should be detailed description of analysis

**Example:**
```python
# First, export data
execute_python_code(code="alerts_df.to_csv('outputs/alerts.csv')")

# Then run complex analysis
run_code_interpreter(
    request="Create heatmap of alerts by Unit and System, plus time series plots",
    input_files=["alerts.csv", "alerts_details.csv"]
)
```

**Returns:** JSON with analysis summary and list of generated files

### 3. `list_output_files(extension=None)`
**Type:** File management  
**Use for:** Check what files exist in outputs/

**Example:**
```python
list_output_files()           # All files
list_output_files("png")      # Only PNG images
list_output_files("csv")      # Only CSV files
```

---

## 🔧 Technical Expert Agent
**Role:** Provides technical expertise on equipment condition

**Tools:** None (domain knowledge only)

**Capabilities:**
- Interprets sensor data and alerts
- Identifies root causes
- Recommends maintenance actions
- Assesses equipment health

**Data Context:**
- Has access to schema documentation for both data files
- Understands alert patterns and sensor readings
- Specializes in mining equipment systems

---

## 📄 Report Generator Agent
**Role:** Creates professional maintenance reports

**Tools:** 1 total

### `create_maintenance_report(title, summary, findings, recommendations, additional_sections, format)`

**Formats:**
- `"pdf"` - Professional PDF report (requires reportlab)
- `"text"` - Formatted text report (fallback)

**Parameters:**
- `title`: Report title
- `summary`: Executive summary
- `findings`: Key findings from analysis
- `recommendations`: List of recommended actions
- `additional_sections`: Dict of extra sections (optional)
- `format`: "pdf" or "text"

**Example:**
```python
create_maintenance_report(
    title="Hydraulic System Analysis - January 2025",
    summary="Analysis of 342 hydraulic alerts across 23 units...",
    findings=[
        "Unit T-045 shows 67 alerts, highest in fleet",
        "Pressure alerts concentrated in pump subsystem",
        "Pattern consistent with worn seals"
    ],
    recommendations=[
        "Immediate inspection of T-045 hydraulic seals",
        "Schedule pressure regulator maintenance for T-032 and T-019",
        "Implement weekly pressure monitoring"
    ],
    format="pdf"
)
```

---

## 👷 Head of Maintenance Agent
**Role:** Main orchestrator coordinating all specialists

**Tools:** 1 total

### `specialist_analysis_func(task, guidance)`

**Internal function** that coordinates:
- Planner Agent
- Data Analyst Agent  
- Technical Expert Agent
- Report Generator Agent

**Console Output:**
Each specialist prints progress with distinctive icon:
```
📋 Planner Agent Starting...
   Task: Create analysis plan...
📋 Planner Agent Response:
   Recommend 3-phase approach...
```

---

## Data Files Available

### `data/alerts_data.parquet` (9 columns)
- **AlertID** - Unique identifier
- **Unit** - Equipment/truck ID
- **Trigger** - What triggered alert
- **Context** - Contextual info
- **Engineer** - Assigned engineer
- **Technician** - Assigned technician
- **Fecha** - Date/timestamp
- **System** - Main system (Hydraulic, Engine, etc.)
- **SubSystem** - Specific subsystem

### `data/alerts_detail.parquet` (7 columns)
- **AlertID** - Links to main alerts table
- **Unit** - Equipment/truck ID
- **Trigger** - Alert trigger ID
- **Variable** - Sensor variable measured
- **Tipo** - Measurement type
- **ValorTendencia** - Trend value/reading
- **Fecha** - Date/timestamp

---

## Output Directories

- **`data/`** - Input data (parquet files from S3)
- **`outputs/`** - Generated files (charts, reports, CSVs)
- **`outputs/trace.json`** - Execution trace logs

---

## Execution Flow Examples

### Simple Question
```
User: "How many alerts do we have?"
  
👷 Head Maintenance
  ↓
📊 Data Analyst → execute_python_code (local, fast)
  ↓
Result: "1,247 total alerts"
```

### Complex Analysis
```
User: "Create comprehensive analysis with multiple charts"

👷 Head Maintenance
  ↓
📋 Planner → Creates 4-step plan
  ↓
📊 Data Analyst → execute_python_code (export to CSV)
                 → run_code_interpreter (complex charts)
  ↓
🔧 Technical Expert → Interprets findings
  ↓
📄 Report Generator → create_maintenance_report (PDF)
  ↓
Result: Full report with multiple visualizations
```

---

## Tool Selection Guide

| Scenario | Recommended Tool | Reason |
|----------|-----------------|--------|
| "How many alerts?" | execute_python_code | Fast, simple query |
| "Show top 10 systems" | execute_python_code | Single aggregation |
| "Create bar chart" | execute_python_code | Single visualization |
| "Explore data structure" | execute_python_code | Quick iteration |
| "Create 5 different charts" | run_code_interpreter | Complex, multiple outputs |
| "Build analysis dashboard" | run_code_interpreter | Multi-step workflow |
| "Statistical modeling" | run_code_interpreter | Advanced analysis |
| "Generate PDF report" | create_maintenance_report | Professional output |

---

## Configuration

### Models
- **Head Maintenance:** gpt-4.1, temperature=0
- **Planner:** gpt-4.1, temperature=0
- **Data Analyst:** gpt-4.1, temperature=0.1
- **Technical Expert:** gpt-4.1, temperature=0.1
- **Report Generator:** gpt-4.1, temperature=0

### Environment Variables
```env
OPENAI_API_KEY=required
AWS_ACCESS_KEY_ID=for_s3_sync
AWS_SECRET_ACCESS_KEY=for_s3_sync
BUCKET_NAME=s3_bucket_name
```

### Session Management
- Uses `OpenAIConversationsSession`
- Maintains context across conversation turns
- Session ID auto-generated per chatbot instance

---

## Agent Icons Reference

- 📋 = Planner
- 📊 = Data Analyst
- 🔧 = Technical Expert
- 📄 = Report Generator
- 👷 = Head of Maintenance

These appear in console output to show which agent is active.

---

## Common Workflows

### Workflow 1: Quick Query
1. User asks simple question
2. Head Maintenance routes to Data Analyst
3. Data Analyst uses `execute_python_code`
4. Returns concise answer

### Workflow 2: Analysis with Chart
1. User requests analysis
2. Planner creates structured plan
3. Data Analyst executes code, creates chart
4. Technical Expert interprets results
5. Conversational summary returned

### Workflow 3: Comprehensive Report
1. User requests detailed analysis
2. Planner creates multi-step plan
3. Data Analyst performs extensive analysis
4. Technical Expert provides expertise
5. Report Generator creates PDF
6. Full report with charts delivered

---

## Error Handling

### execute_python_code
- 60s timeout → "Execution exceeded time limit"
- Syntax error → Returns error with line number
- Import error → "Package not installed: X"

### run_code_interpreter
- Missing files → "File not found: X"
- Invalid request → "Must provide clear analysis request"
- No files generated → Extracts `<reason>` tag from error

### create_maintenance_report
- Missing reportlab → Falls back to text format
- Invalid parameters → Returns error description

---

## Best Practices

✅ Start with `execute_python_code` for exploration  
✅ Use `run_code_interpreter` for complex multi-chart analysis  
✅ Export to CSV before using Code Interpreter  
✅ Use descriptive filenames for saved outputs  
✅ Close matplotlib figures with `plt.close()`  
✅ Print key insights in code execution  
✅ Request formal reports only when needed  

---

For detailed guides, see:
- **DUAL_CODE_EXECUTION.md** - Complete execution guide
- **CODE_EXECUTION_EXAMPLE.md** - Local execution examples
- **QUICKSTART.md** - Setup and usage
- **README.md** - Full system documentation
