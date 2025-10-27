# Dual Code Execution System

The Data Analyst agent now has **two tools** for executing Python code, allowing it to choose the best execution environment based on the analysis requirements.

## Tool Options

### 1. `execute_python_code` - Local Execution

**Purpose:** Fast, iterative analysis for exploration and simple tasks

**Characteristics:**
- Runs code locally on your machine
- 60-second timeout limit
- Output limited to 60KB
- Direct output in conversation
- Immediate results

**Best For:**
- Data exploration and schema inspection
- Quick aggregations and statistics
- Simple visualizations
- Iterative development
- Fast turnaround queries

**Example Usage:**
```python
execute_python_code(
    code="""
import pandas as pd
from pathlib import Path

data_dir = Path("data")
alerts_df = pd.read_parquet(data_dir / "alerts_data.parquet")

print(f"Total alerts: {len(alerts_df)}")
print(f"Unique Systems: {alerts_df['System'].nunique()}")
print(alerts_df['System'].value_counts().head())
""",
    description="Explore alerts data structure"
)
```

---

### 2. `run_code_interpreter` - Cloud Execution (OpenAI)

**Purpose:** Complex, multi-step analysis leveraging OpenAI's code generation

**Characteristics:**
- Runs in OpenAI's cloud environment
- No timeout constraints
- OpenAI generates optimized code automatically
- Returns download links for all generated files
- Can handle large, complex workflows

**Best For:**
- Advanced statistical modeling
- Multiple interconnected visualizations
- Complex data transformations
- Multi-step analysis pipelines
- When you want AI to auto-generate the analysis code

**Requirements:**
1. Data must be in outputs/ directory as CSV files
2. Must specify `input_files` parameter (list of files in outputs/)
3. Provide clear `request` describing the desired analysis

**Example Workflow:**

**Step 1: Export data to CSV (using execute_python_code)**
```python
execute_python_code(
    code="""
import pandas as pd
from pathlib import Path

data_dir = Path("data")
output_dir = Path("outputs")

alerts_df = pd.read_parquet(data_dir / "alerts_data.parquet")
alerts_details_df = pd.read_parquet(data_dir / "alerts_detail.parquet")

alerts_df.to_csv(output_dir / "alerts.csv", index=False)
alerts_details_df.to_csv(output_dir / "alerts_details.csv", index=False)

print("Data exported for Code Interpreter")
""",
    description="Export parquet to CSV for cloud analysis"
)
```

**Step 2: Run complex analysis (using run_code_interpreter)**
```python
run_code_interpreter(
    request="""
    Perform comprehensive alert analysis:
    1. Create a heatmap showing alert frequency by Unit and System
    2. Generate time series plots of alerts grouped by week and System
    3. Calculate correlation matrix for sensor variables in alerts_details
    4. Create a summary dashboard combining all visualizations
    Save all outputs as high-quality PNG files.
    """,
    input_files=["alerts.csv", "alerts_details.csv"]
)
```

**Returns:**
```json
{
    "analysis": "Completed comprehensive analysis. Created 4 visualizations...",
    "files": [
        "alert_heatmap.png",
        "timeseries_by_system.png", 
        "correlation_matrix.png",
        "summary_dashboard.png"
    ]
}
```

---

### 3. `list_output_files` - File Management

**Purpose:** List files in outputs directory

**Usage:**
```python
# List all files
list_output_files()

# List only PNG images
list_output_files(extension="png")

# List only CSV files
list_output_files(extension="csv")
```

---

## Decision Guide: Which Tool to Use?

### Use `execute_python_code` when:
- ✅ Exploring data for the first time
- ✅ Quick stats or aggregations needed
- ✅ Single visualization required
- ✅ Iterating on analysis approach
- ✅ Fast response needed

### Use `run_code_interpreter` when:
- ✅ Multiple complex visualizations needed
- ✅ Multi-step analysis pipeline required
- ✅ Want OpenAI to generate optimized code
- ✅ Analysis might take longer than 60 seconds
- ✅ Need automatic file management and download links

---

## Agent Workflow Example

### Simple Request: "How many alerts do we have?"
```
Agent uses: execute_python_code
Reason: Simple query, fast answer needed
```

### Medium Request: "Show me alert trends by system"
```
Agent uses: execute_python_code
Reason: Single visualization, straightforward analysis
```

### Complex Request: "Create comprehensive analysis with heatmaps, correlations, and time series for all systems"
```
Agent workflow:
1. execute_python_code → Export data to CSV
2. run_code_interpreter → Complex multi-chart analysis
Reason: Multiple visualizations, complex workflow, benefits from AI code generation
```

---

## Technical Implementation

### Local Execution Flow
1. Agent writes Python code
2. Code wrapped with imports and environment setup
3. Executed via subprocess with 60s timeout
4. Output captured and returned
5. Any saved files remain in outputs/

### Cloud Execution Flow
1. Agent identifies need for complex analysis
2. Exports data to CSV using `execute_python_code`
3. Calls `run_code_interpreter` with request and file list
4. Files uploaded to OpenAI
5. OpenAI generates and executes code
6. Generated files downloaded to outputs/
7. Returns JSON with analysis summary and file paths

---

## Configuration

Both tools use the same data sources and output directory:
- **Data Directory:** `data/` (contains alerts_data.parquet, alerts_detail.parquet)
- **Output Directory:** `outputs/` (for all saved files)
- **Model:** gpt-4.1 (configurable in config.py)
- **Temperature:** 0 for code interpreter (deterministic), 0.1 for data analyst (slight creativity)

---

## Benefits of Dual System

1. **Flexibility:** Choose execution environment based on task complexity
2. **Speed:** Local execution for quick queries
3. **Power:** Cloud execution for complex analysis
4. **AI Assistance:** OpenAI can auto-generate analysis code
5. **File Management:** Code Interpreter handles file downloads automatically
6. **No Limits:** Cloud execution removes timeout and size constraints

---

## Security & Privacy Notes

- **Local Execution:** Data never leaves your machine
- **Cloud Execution:** Data uploaded to OpenAI for analysis (ensure compliance with data policies)
- **File Storage:** All outputs saved locally in outputs/ directory
- **API Keys:** Requires OPENAI_API_KEY environment variable for cloud execution

---

## See Also

- `CODE_EXECUTION_EXAMPLE.md` - Detailed examples of local code execution
- `prompts/code_interpreter.md` - Instructions for OpenAI Code Interpreter
- `prompts/data_analyst_base.md` - Data Analyst agent instructions with tool selection guidance
