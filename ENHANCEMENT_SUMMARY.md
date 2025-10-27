# Enhancement Summary: Dual Code Execution & Agent Output Visibility

This document summarizes the recent enhancements to the maintenance multi-agent system.

## Date
January 2025

## Changes Implemented

### 1. Data Schema Documentation ✅

**Problem:** Agents didn't have context about the actual data structure

**Solution:** Added comprehensive schema documentation to agent prompts

**Files Modified:**
- `prompts/data_analyst_base.md` - Added schema for both parquet files
- `prompts/technical_expert_base.md` - Added data context section

**Schema Details:**
- **alerts_data.parquet** (9 columns): AlertID, Unit, Trigger, Context, Engineer, Technician, Fecha, System, SubSystem
- **alerts_detail.parquet** (7 columns): AlertID, Unit, Trigger, Variable, Tipo, ValorTendencia, Fecha

---

### 2. Agent Output Visibility ✅

**Problem:** Too many files made it hard to track individual agent responses

**Solution:** Added console output printing with distinctive icons

**Files Modified:**
- `maintenance_agents/head_maintenance.py`

**Implementation:**
```python
AGENT_ICONS = {
    "planner": "📋",
    "data_analyst": "📊",
    "technical_expert": "🔧",
    "report_generator": "📄",
    "head_maintenance": "👷"
}
```

**Output Format:**
```
📋 Planner Agent Starting...
   Task: Analyze alert trends for hydraulic system...
   
📋 Planner Agent Response:
   I recommend a 3-step analysis: 1) Data exploration...
```

Each agent prints:
1. Starting message with icon and truncated task (first 100 chars)
2. Response message with icon and truncated output (first 300 chars)

---

### 3. OpenAI Code Interpreter Integration ✅

**Problem:** Local code execution has 60s timeout limit, can't handle complex analysis

**Solution:** Added cloud-based OpenAI Code Interpreter as second execution option

**New Files Created:**
- `prompts/code_interpreter.md` - Maintenance-specific instructions for Code Interpreter
- `DUAL_CODE_EXECUTION.md` - Complete guide to both execution modes

**Files Modified:**
- `tools.py` - Added `run_code_interpreter()` and `list_output_files()` functions
- `prompts/data_analyst_base.md` - Updated to document both execution tools

**New Tools:**

#### `run_code_interpreter(request: str, input_files: list[str]) -> str`
- Executes complex analysis in OpenAI's cloud environment
- No timeout constraints
- OpenAI auto-generates optimized code
- Returns JSON with analysis summary and generated file list
- Downloads all generated files to outputs/ directory

**Workflow:**
```python
# Step 1: Export data to CSV using execute_python_code
execute_python_code(code="alerts_df.to_csv('outputs/alerts.csv')")

# Step 2: Run complex analysis using Code Interpreter
run_code_interpreter(
    request="Create heatmap, timeseries, and correlation matrix",
    input_files=["alerts.csv", "alerts_details.csv"]
)
```

#### `list_output_files(extension: str = None) -> str`
- Lists all files in outputs/ directory
- Optional filtering by extension

---

## Tool Comparison

| Feature | execute_python_code | run_code_interpreter |
|---------|-------------------|---------------------|
| **Execution Location** | Local machine | OpenAI cloud |
| **Timeout** | 60 seconds | None |
| **Output Limit** | 60KB | None |
| **Code Generation** | You write code | AI writes code |
| **File Management** | Manual | Automatic |
| **Best For** | Quick analysis | Complex workflows |
| **Data Privacy** | Never leaves machine | Uploaded to OpenAI |

---

## Decision Guide

### Use `execute_python_code` when:
- ✅ Exploring data structure
- ✅ Quick statistics/aggregations
- ✅ Simple visualizations
- ✅ Iterative development
- ✅ Data must stay local

### Use `run_code_interpreter` when:
- ✅ Multiple complex visualizations
- ✅ Multi-step analysis pipeline
- ✅ Analysis might exceed 60 seconds
- ✅ Want AI to auto-generate code
- ✅ Need automatic file downloads

---

## Updated Architecture

### Data Analyst Agent Tools (3 tools total)

1. **execute_python_code** - Local execution
   - Subprocess with 60s timeout
   - Direct output to conversation
   - Pre-imported: pandas, numpy, matplotlib, seaborn

2. **run_code_interpreter** - Cloud execution
   - Uploads files to OpenAI
   - Creates response with code_interpreter container
   - Downloads generated files
   - Returns JSON with analysis + file list

3. **list_output_files** - File management
   - Lists files in outputs/
   - Optional extension filter

---

## Example Usage Scenarios

### Scenario 1: Quick Data Exploration
```
User: "How many alerts do we have?"

Agent uses: execute_python_code
Code:
  import pandas as pd
  alerts_df = pd.read_parquet("data/alerts_data.parquet")
  print(f"Total alerts: {len(alerts_df)}")
  
Result: Fast, direct answer
```

### Scenario 2: Simple Visualization
```
User: "Show me alerts by system"

Agent uses: execute_python_code
Code:
  # Load data, create bar chart, save to outputs/
  
Result: Single chart generated locally
```

### Scenario 3: Comprehensive Analysis
```
User: "Create complete analysis with heatmaps, trends, and correlations"

Agent workflow:
  1. execute_python_code → Export to CSV
  2. run_code_interpreter → Complex multi-chart analysis
  
Result: Multiple high-quality visualizations, auto-downloaded
```

---

## Agent Console Output Example

```
👷 Head of Maintenance: Processing your request...

📋 Planner Agent Starting...
   Task: Create comprehensive analysis plan for hydraulic system alerts over last 30 days...

📋 Planner Agent Response:
   I recommend a 4-phase analysis: 1) Data exploration to understand alert volume and distribution, 2) Trend analysis to identify patterns, 3) Root cause investigation focusing on high-frequency units, 4) Technical assessment of critical alerts...

📊 Data Analyst Agent Starting...
   Task: Following the plan, first explore hydraulic alerts data structure and volume...

📊 Data Analyst Agent Response:
   Analysis complete. Found 342 hydraulic alerts across 23 units. Top 3 units: T-045 (67 alerts), T-032 (54 alerts), T-019 (48 alerts). Created visualization showing alert frequency by unit and subsystem. Saved: hydraulic_alerts_distribution.png...

🔧 Technical Expert Agent Starting...
   Task: Assess technical implications of high alert frequency in Units T-045, T-032, T-019...

🔧 Technical Expert Agent Response:
   Critical finding: All three units show elevated pressure alerts in hydraulic pump subsystem. Unit T-045 exhibits warning pattern consistent with worn seals. Recommend immediate inspection of hydraulic seals and pressure regulators. Units T-032 and T-019 show similar but less severe patterns...

📄 Report Generator Agent Starting...
   Task: Generate comprehensive maintenance report with findings and recommendations...

📄 Report Generator Agent Response:
   Professional PDF report generated: hydraulic_system_analysis_report_20250115.pdf. Includes executive summary, detailed findings, visualizations, and prioritized action items. Report sections: 1) Alert Overview, 2) Trend Analysis, 3) Critical Units, 4) Recommendations...

👷 Head of Maintenance: Analysis complete. Created comprehensive report with actionable recommendations.
```

---

## Technical Implementation Details

### Code Interpreter Flow

1. **File Upload:**
   ```python
   client = OpenAI()
   file_ids = []
   for file_path in input_files:
       with open(outputs_dir() / file_path, "rb") as f:
           uploaded = client.files.create(file=f, purpose="user_data")
           file_ids.append(uploaded.id)
   ```

2. **Execution:**
   ```python
   resp = client.responses.create(
       model="gpt-4.1",
       tools=[{"type": "code_interpreter", "container": {"type": "auto", "file_ids": file_ids}}],
       instructions=CODE_INTERPRETER_INSTRUCTIONS,
       input=request,
       temperature=0
   )
   ```

3. **File Download:**
   ```python
   # Extract container_id from response
   # Call containers API to list generated files
   # Download each file to outputs/ directory
   # Return JSON with analysis text and file list
   ```

### Error Handling

- Validates `request` is non-empty string
- Validates `input_files` is non-empty list
- Checks all files exist before upload
- Parses `<reason>` tags from Code Interpreter errors
- Raises ValueError with helpful messages

---

## Configuration Updates

### Environment Variables (no changes)
```env
OPENAI_API_KEY=required_for_both_tools
AWS_ACCESS_KEY_ID=for_s3_data
AWS_SECRET_ACCESS_KEY=for_s3_data
BUCKET_NAME=s3_bucket_name
```

### Dependencies Added
```
requests  # For Code Interpreter file downloads
```

---

## Testing Recommendations

### Test Case 1: Local Execution
```python
# Simple query
chatbot.chat("How many alerts are in the database?")
# Expected: Fast response using execute_python_code
```

### Test Case 2: Cloud Execution
```python
# Complex request
chatbot.chat("Create comprehensive analysis with heatmaps, time series, and correlation matrices for all systems")
# Expected: Uses run_code_interpreter, returns multiple visualizations
```

### Test Case 3: Agent Output Visibility
```python
# Check console output shows icons
# Expected: See 📋📊🔧📄👷 icons in output
```

### Test Case 4: Tool Selection
```python
# Quick question
chatbot.chat("What's the most common alert type?")
# Expected: execute_python_code (fast, simple)

# Complex question  
chatbot.chat("Show me multi-dimensional analysis of alerts")
# Expected: run_code_interpreter (complex, multiple outputs)
```

---

## Benefits Achieved

✅ **Visibility:** Console output shows exactly what each agent is doing
✅ **Flexibility:** Two execution modes for different complexity levels
✅ **Power:** No timeout limits for complex analysis
✅ **Context:** Agents have schema documentation
✅ **Automation:** Code Interpreter auto-generates optimal code
✅ **Files:** Automatic download of all generated visualizations
✅ **Speed:** Local execution still available for quick queries

---

## Files Created/Modified

### New Files
- `prompts/code_interpreter.md` (90+ lines)
- `DUAL_CODE_EXECUTION.md` (250+ lines)
- `ENHANCEMENT_SUMMARY.md` (this file)

### Modified Files
- `tools.py` - Added run_code_interpreter, list_output_files, imports
- `maintenance_agents/head_maintenance.py` - Added AGENT_ICONS, print statements
- `prompts/data_analyst_base.md` - Added schema docs, tool selection guide
- `prompts/technical_expert_base.md` - Added data context section
- `README.md` - Added dual execution reference, documentation links

---

## Backward Compatibility

✅ All existing functionality preserved
✅ `execute_python_code` still works exactly as before
✅ Session memory unchanged
✅ S3 data sync unchanged
✅ Report generation unchanged
✅ All existing agent behavior intact

New features are **additive only** - nothing was removed or broken.

---

## Future Enhancements (Optional)

- [ ] Add streaming output for long-running Code Interpreter tasks
- [ ] Cache Code Interpreter results for repeated queries
- [ ] Add `read_file()` and `write_markdown()` helper tools
- [ ] Implement automatic tool selection based on query complexity
- [ ] Add cost tracking for local vs cloud execution
- [ ] Create web dashboard for visualizing agent outputs

---

## Summary

The maintenance multi-agent system now provides:

1. **Clear visibility** into individual agent responses with distinctive icons
2. **Flexible execution** with both local and cloud code execution
3. **Schema awareness** with documented data structures
4. **No limits** on analysis complexity using OpenAI Code Interpreter
5. **Professional quality** with automatic file management and downloads

The system is ready for both quick conversational queries and comprehensive deep-dive analysis, with agents that clearly communicate their progress and findings.
