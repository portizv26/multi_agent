# Code Execution Capability - How It Works

## Overview

The Data Analyst agent doesn't use hardcoded tools with fixed schema assumptions. Instead, it has the ability to **write and execute custom Python code** based on the actual data structure it discovers.

## Why This Approach?

✅ **No schema assumptions**: Works with any data structure in the parquet files  
✅ **Flexible analysis**: Adapts to user requirements dynamically  
✅ **Full Python power**: Access to pandas, numpy, matplotlib, seaborn  
✅ **Discoverable**: First explores data, then analyzes  

## How It Works

### Step 1: Data Discovery

When asked to analyze data, the agent first explores the structure:

```python
# Agent writes this code
import pandas as pd
from pathlib import Path

data_dir = Path("data")
alerts_df = pd.read_parquet(data_dir / "alerts_data.parquet")

print(f"Columns: {list(alerts_df.columns)}")
print(f"Shape: {alerts_df.shape}")
print(f"Sample data:\n{alerts_df.head()}")
```

**Output:**
```
Columns: ['timestamp', 'truck_id', 'alert_type', 'severity', 'component']
Shape: (1247, 5)
Sample data:
   timestamp  truck_id    alert_type severity    component
0  2025-01-15    T-045  hydraulic_pressure  high  pump_assembly
...
```

### Step 2: Targeted Analysis

Based on discovered schema, agent writes specific analysis:

```python
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Load data
data_dir = Path("data")
alerts_df = pd.read_parquet(data_dir / "alerts_data.parquet")

# Analyze - using actual column names discovered
alert_counts = alerts_df['alert_type'].value_counts()

print("Top 5 Alert Types:")
for alert_type, count in alert_counts.head(5).items():
    pct = (count / len(alerts_df)) * 100
    print(f"  {alert_type}: {count} ({pct:.1f}%)")

# Create visualization
plt.figure(figsize=(10, 6))
alert_counts.head(10).plot(kind='bar')
plt.title('Top 10 Alert Types')
plt.xlabel('Alert Type')
plt.ylabel('Count')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()

output_dir = Path("outputs")
plt.savefig(output_dir / "alert_types_distribution.png", dpi=300)
plt.close()

print("\nChart saved: alert_types_distribution.png")
```

**Output:**
```
Top 5 Alert Types:
  hydraulic_pressure: 342 (27.4%)
  engine_temperature: 198 (15.9%)
  brake_wear: 156 (12.5%)
  tire_pressure: 134 (10.7%)
  electrical_fault: 89 (7.1%)

Chart saved: alert_types_distribution.png
```

### Step 3: Agent Communicates Results

The agent receives the code execution output and presents it conversationally:

```
I've analyzed the alerts data. Here are the key findings:

Top 5 alert types:
- Hydraulic pressure: 342 alerts (27.4%) - This is our biggest concern
- Engine temperature: 198 alerts (15.9%)
- Brake wear: 156 alerts (12.5%)
- Tire pressure: 134 alerts (10.7%)
- Electrical fault: 89 alerts (7.1%)

I've created a bar chart visualizing the top 10 alert types, saved as 
alert_types_distribution.png in the outputs folder.
```

## Example User Interactions

### Example 1: Equipment-Specific Analysis

**User:** "Which trucks have the most alerts?"

**Agent writes & executes:**
```python
import pandas as pd
from pathlib import Path

data_dir = Path("data")
alerts_df = pd.read_parquet(data_dir / "alerts_data.parquet")

# Group by truck and count
truck_alerts = alerts_df.groupby('truck_id').size().sort_values(ascending=False)

print("Top 5 trucks by alert count:")
for truck, count in truck_alerts.head(5).items():
    print(f"  {truck}: {count} alerts")
```

### Example 2: Time-Based Analysis

**User:** "Show me alert trends over the past 3 months"

**Agent writes & executes:**
```python
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime, timedelta

data_dir = Path("data")
alerts_df = pd.read_parquet(data_dir / "alerts_data.parquet")

# Convert timestamp and filter last 3 months
alerts_df['timestamp'] = pd.to_datetime(alerts_df['timestamp'])
three_months_ago = datetime.now() - timedelta(days=90)
recent_alerts = alerts_df[alerts_df['timestamp'] >= three_months_ago]

# Daily trend
daily_counts = recent_alerts.groupby(recent_alerts['timestamp'].dt.date).size()

# Plot
plt.figure(figsize=(12, 6))
plt.plot(daily_counts.index, daily_counts.values)
plt.title('Daily Alert Trend - Last 3 Months')
plt.xlabel('Date')
plt.ylabel('Number of Alerts')
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)
plt.tight_layout()

output_dir = Path("outputs")
plt.savefig(output_dir / "alert_trend_3months.png", dpi=300)
plt.close()

print(f"Analyzed {len(recent_alerts)} alerts from last 3 months")
print(f"Average: {daily_counts.mean():.1f} alerts per day")
print("Chart saved: alert_trend_3months.png")
```

### Example 3: Correlation Analysis

**User:** "Are certain alert types more common on specific trucks?"

**Agent writes & executes:**
```python
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path

data_dir = Path("data")
alerts_df = pd.read_parquet(data_dir / "alerts_data.parquet")

# Create cross-tabulation
crosstab = pd.crosstab(alerts_df['truck_id'], alerts_df['alert_type'])

# Create heatmap
plt.figure(figsize=(14, 10))
sns.heatmap(crosstab, annot=True, fmt='d', cmap='YlOrRd')
plt.title('Alert Types by Truck - Heatmap')
plt.xlabel('Alert Type')
plt.ylabel('Truck ID')
plt.tight_layout()

output_dir = Path("outputs")
plt.savefig(output_dir / "truck_alert_heatmap.png", dpi=300)
plt.close()

# Find patterns
for truck in crosstab.index[:5]:
    top_alert = crosstab.loc[truck].idxmax()
    count = crosstab.loc[truck].max()
    print(f"{truck}: Most common alert is {top_alert} ({count} occurrences)")

print("\nHeatmap saved: truck_alert_heatmap.png")
```

## Advantages Over Hardcoded Tools

| Hardcoded Tools | Code Execution |
|----------------|----------------|
| Fixed schema assumptions | Discovers schema dynamically |
| Limited to predefined analyses | Unlimited analysis possibilities |
| Schema changes break tools | Adapts to any schema |
| Can't combine multiple analyses | Can write complex multi-step analysis |
| Fixed visualization types | Any matplotlib/seaborn visualization |
| Requires code updates for new analysis | Agent adapts immediately |

## Security & Safety

- Code runs in subprocess with 60-second timeout
- No network access from executed code
- Limited to data analysis operations
- Output is captured and returned safely
- Temporary files are cleaned up automatically

## Best Practices for Agents

The agent is prompted to:

1. **Always explore first**: Don't assume schema, discover it
2. **Use descriptive filenames**: `hydraulic_alerts_trend.png` not `chart_123.png`
3. **Print key insights**: Use print() to communicate findings
4. **Close plots**: Always call `plt.close()` after saving
5. **Handle errors gracefully**: Use try-except when appropriate
6. **Comment complex code**: Explain analysis logic

This approach gives maximum flexibility while maintaining safety and reliability!
