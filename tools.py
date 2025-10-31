# ---------------------------------------------------------------------------
# Standard library imports
# ---------------------------------------------------------------------------

import os
import json
from pathlib import Path
import subprocess
import sys
import uuid
from datetime import datetime
import re
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

# ---------------------------------------------------------------------------
# Third-party imports
# ---------------------------------------------------------------------------

import requests
from openai import OpenAI

# ---------------------------------------------------------------------------
# Local package imports
# ---------------------------------------------------------------------------

from agents import function_tool
from utils import outputs_dir, repo_path, load_prompt

# ---------------------------------------------------------------------------
# Repository paths & globals
# ---------------------------------------------------------------------------

OUTPUT_DIR = outputs_dir()
CODE_INTERPRETER_INSTRUCTIONS = load_prompt("code_interpreter.md")

# ---------------------------------------------------------------------------
# Session Management
# ---------------------------------------------------------------------------

def get_session_output_dir(session_id: str = None) -> Path:
    """Get the output directory for a specific session."""
    if session_id:
        session_dir = outputs_dir() / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        return session_dir
    return outputs_dir()

# ---------------------------------------------------------------------------
# Python Code Execution Tool for Data Analysis
# ---------------------------------------------------------------------------

def make_execute_python_code(session_id: str = None):
    """Factory function to create execute_python_code with session_id."""
    
    @function_tool
    def execute_python_code(code: str, description: str = "") -> str:
        """
        Execute Python code for data analysis and visualization.
        
        This tool allows the data analyst to write and execute custom Python code
        to analyze the alerts data, create visualizations, and perform any data operations.
        
        IMPORTANT: The following are PRE-SET for you - DO NOT redefine them in your code:
        - data_dir: Absolute Path to data directory (use directly)
        - output_dir: Absolute Path to outputs directory (use directly)
        - pandas, numpy, matplotlib.pyplot, seaborn (already imported)
        
        Your code has access to:
        - pandas (imported as pd)
        - numpy (imported as np)
        - matplotlib.pyplot (imported as plt)
        - seaborn (imported as sns)
        - Data files at: data_dir / "alerts_data.parquet" and data_dir / "alerts_detail.parquet"
        - Output directory: output_dir for saving charts and files
        
        Args:
            code: Python code to execute
            description: Description of what the code does (for documentation)
            
        Returns:
            JSON string with execution results, output, or error messages
            
        Example:
            code = '''
            import pandas as pd
            import matplotlib.pyplot as plt

            # Load data - data_dir is already set, just use it
            alerts_df = pd.read_parquet(data_dir / "alerts_data.parquet")

            # Analyze
            print(f"Total alerts: {{len(alerts_df)}}")
            print(f"Columns: {{list(alerts_df.columns)}}")

            # Create visualization
            plt.figure(figsize=(10, 6))
            # ... plotting code ...
            plt.savefig("outputs/my_chart.png")
            plt.close()

            print("Analysis complete")
            '''
        """
        try:
            # Prepare the execution environment
            data_dir = repo_path("data")
            output_dir = get_session_output_dir(session_id)
            
            # Create a complete script with imports and environment setup
            full_script = f"""
            import pandas as pd
            import numpy as np
            import matplotlib.pyplot as plt
            import seaborn as sns
            import json
            from pathlib import Path
            import sys
            import warnings
            warnings.filterwarnings("ignore")

            # Set up paths
            data_dir = Path(r"{data_dir}")
            output_dir = Path(r"{output_dir}")

            # Ensure output directory exists
            output_dir.mkdir(parents=True, exist_ok=True)

            # User code starts here
            {code}
            """
            
            # Create a temporary file to execute
            temp_script = output_dir / f"temp_analysis_{uuid.uuid4().hex[:8]}.py"
            
            with open(temp_script, 'w', encoding='utf-8') as f:
                f.write(full_script)
            
            # Execute the script and capture output
            result = subprocess.run(
                [sys.executable, str(temp_script)],
                capture_output=True,
                text=True,
                timeout=60  # 60 second timeout
            )
            
            # Clean up temp file
            temp_script.unlink()
            
            # Prepare response
            response = {
                "success": result.returncode == 0,
                "description": description,
                "stdout": result.stdout,
                "stderr": result.stderr if result.stderr else None,
                "return_code": result.returncode
            }
            
            return json.dumps(response, indent=2)
            
        except subprocess.TimeoutExpired:
            return json.dumps({
                "success": False,
                "error": "Code execution timed out after 60 seconds"
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": f"Execution failed: {str(e)}"
            })
    
    return execute_python_code


# ---------------------------------------------------------------------------
# OpenAI Code Interpreter Tool (Cloud-based)
# ---------------------------------------------------------------------------

def code_interpreter_error_handler(ctx, error):
    """Custom error handler for run_code_interpreter."""
    return (
        "Error running code interpreter. "
        "You must provide BOTH a clear analysis request and a non-empty list of input_files (relative to outputs/). "
        f"Details: {str(error)}"
    )


def make_run_code_interpreter(session_id: str = None):
    """Factory function to create run_code_interpreter with session_id."""
    
    @function_tool(failure_error_function=code_interpreter_error_handler)
    def run_code_interpreter(request: str, input_files: list[str]) -> str:
        """
        Execute advanced data analysis using OpenAI's Code Interpreter (cloud-based).
        
        Use this tool for complex analysis that benefits from OpenAI's cloud environment,
        especially for multi-step analysis, advanced visualizations, or when you want
        OpenAI to handle the code generation and execution.
        
        Args:
            request: Clear description of the analysis to perform. Examples:
                - "Create a heatmap showing alert frequency by Unit and System"
                - "Analyze correlation between Variables in alerts_details and create scatter plots"
                - "Generate time series plot of alerts grouped by day and System"
                - "Calculate statistics for each SubSystem and create comparison charts"
            input_files: List of file paths relative to outputs/ directory.
                These should be CSV or parquet files with the alert data.
                Example: ["alerts.csv", "alerts_details.csv"]
        
        Returns:
            JSON string with analysis summary and list of generated files with download links
        """
        # Input validation
        if not request or not isinstance(request, str):
            raise ValueError("The 'request' must be a non-empty string describing the analysis.")
        if not input_files or not isinstance(input_files, list) or not all(isinstance(f, str) for f in input_files):
            raise ValueError("'input_files' must be a non-empty list of file paths (strings) relative to outputs/.")

        client = OpenAI()
        file_ids = []
        
        # Upload files to OpenAI
        for file_path in input_files:
            abs_path = get_session_output_dir(session_id) / file_path
            if not abs_path.exists():
                raise ValueError(
                    f"File not found: {file_path}. "
                    "Ensure the file exists in the outputs/ directory."
                )
            with abs_path.open("rb") as f:
                uploaded = client.files.create(file=f, purpose="user_data")
                file_ids.append(uploaded.id)

        # Run code interpreter
        resp = client.responses.create(
            model="gpt-4.1",
            tools=[
                {
                    "type": "code_interpreter",
                    "container": {"type": "auto", "file_ids": file_ids}
                }
            ],
            instructions=CODE_INTERPRETER_INSTRUCTIONS,
            input=request,
            temperature=0,
        )

        output_text = resp.output_text
        
        # Extract container_id
        raw = resp.model_dump() if hasattr(resp, 'model_dump') else resp.__dict__
        container_id = None
        if "output" in raw:
            for item in raw["output"]:
                if item.get("type") == "code_interpreter_call" and "container_id" in item:
                    container_id = item["container_id"]

        # Download generated files
        downloaded_files = []
        if container_id:
            api_key = os.environ["OPENAI_API_KEY"]
            url = f"https://api.openai.com/v1/containers/{container_id}/files"
            headers = {"Authorization": f"Bearer {api_key}"}
            resp_files = requests.get(url, headers=headers)
            resp_files.raise_for_status()
            files = resp_files.json().get("data", [])
            
            for f in files:
                # Only download files generated by code interpreter (not user uploads)
                if f["source"] != "user":
                    filename = f.get("path", "").split("/")[-1]
                    cfile_id = f["id"]
                    url_download = f"https://api.openai.com/v1/containers/{container_id}/files/{cfile_id}/content"
                    resp_download = requests.get(url_download, headers=headers)
                    resp_download.raise_for_status()
                    
                    # Save to session output directory
                    out_path = get_session_output_dir(session_id) / filename
                    with open(out_path, "wb") as out:
                        out.write(resp_download.content)
                    downloaded_files.append(filename)

        # If no files generated, check for error reason
        if not downloaded_files:
            match = re.search(r'<reason>(.*?)</reason>', output_text, re.DOTALL)
            if match:
                reason = match.group(1).strip()
                raise ValueError(reason)
            raise ValueError("No files were generated. The analysis may have failed or requires different data.")

        return json.dumps({
            "analysis": output_text,
            "files": downloaded_files,
        })
    
    return run_code_interpreter


def make_list_output_files(session_id: str = None):
    """Factory function to create list_output_files with session_id."""
    
    @function_tool
    def list_output_files(extension: str = None) -> str:
        """
        List all files in the outputs directory.
        
        Args:
            extension: Optional file extension to filter by (e.g., 'png', 'csv', 'parquet')
            
        Returns:
            JSON list of filenames in the outputs directory
        """
        out_dir = get_session_output_dir(session_id)
        if extension:
            files = [f.name for f in out_dir.glob(f'*.{extension}') if f.is_file()]
        else:
            files = [f.name for f in out_dir.iterdir() if f.is_file()]
        return json.dumps({"files": files})
    
    return list_output_files


# ---------------------------------------------------------------------------
# Report Generation Tools
# ---------------------------------------------------------------------------

def make_create_maintenance_report(session_id: str = None):
    """Factory function to create create_maintenance_report with session_id."""
    
    @function_tool
    def create_maintenance_report(title: str, findings: str, recommendations: str, charts: str = "") -> str:
        """
        Create a comprehensive maintenance report in PDF format.
        
        Args:
            title: Report title
            findings: Key findings from the analysis
            recommendations: Maintenance recommendations
            charts: Comma-separated list of chart filenames to include (e.g., "chart1.png,chart2.png")
        """
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            
            # Parse charts string into list
            charts_list = [c.strip() for c in charts.split(",")] if charts else []
            
            # Create filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"maintenance_report_{timestamp}.pdf"
            filepath = get_session_output_dir(session_id) / filename
            
            # Create PDF
            doc = SimpleDocTemplate(str(filepath), pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                textColor=colors.darkblue,
                alignment=1  # Center alignment
            )
            story.append(Paragraph(title, title_style))
            story.append(Spacer(1, 20))
            
            # Date
            date_str = datetime.now().strftime("%B %d, %Y")
            story.append(Paragraph(f"Report Date: {date_str}", styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Executive Summary
            story.append(Paragraph("Executive Summary", styles['Heading2']))
            story.append(Paragraph(findings[:500] + "..." if len(findings) > 500 else findings, styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Key Findings
            story.append(Paragraph("Key Findings", styles['Heading2']))
            story.append(Paragraph(findings, styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Charts/Visualizations
            if charts_list:
                story.append(Paragraph("Data Analysis and Visualizations", styles['Heading2']))
                for chart_filename in charts_list:
                    chart_path = get_session_output_dir(session_id) / chart_filename
                    if chart_path.exists():
                        try:
                            story.append(Image(str(chart_path), width=6*inch, height=4*inch))
                            story.append(Spacer(1, 10))
                        except Exception as e:
                            story.append(Paragraph(f"Could not load chart: {chart_filename}", styles['Normal']))
                story.append(PageBreak())
            
            # Recommendations
            story.append(Paragraph("Maintenance Recommendations", styles['Heading2']))
            story.append(Paragraph(recommendations, styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Footer
            story.append(Spacer(1, 40))
            story.append(Paragraph("This report was generated by an AI-powered maintenance analysis system.", styles['Italic']))
            
            # Build PDF
            doc.build(story)
            
            return json.dumps({
                "success": True,
                "filename": filename,
                "filepath": str(filepath),
                "title": title
            })
            
        except ImportError:
            # Fallback to simple text report if reportlab not available
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"maintenance_report_{timestamp}.txt"
            filepath = get_session_output_dir(session_id) / filename
            
            with open(filepath, 'w') as f:
                f.write(f"MAINTENANCE ANALYSIS REPORT\n")
                f.write(f"{'='*50}\n\n")
                f.write(f"Title: {title}\n")
                f.write(f"Date: {datetime.now().strftime('%B %d, %Y')}\n\n")
                f.write(f"KEY FINDINGS:\n{findings}\n\n")
                f.write(f"RECOMMENDATIONS:\n{recommendations}\n\n")
                if charts_list:
                    f.write(f"CHARTS GENERATED:\n")
                    for chart in charts_list:
                        f.write(f"- {chart}\n")
            
            return json.dumps({
                "success": True,
                "filename": filename,
                "filepath": str(filepath),
                "title": title,
                "note": "Generated as text file (install reportlab for PDF)"
            })
            
        except Exception as e:
            return json.dumps({"error": f"Report generation failed: {str(e)}"})
    
    return create_maintenance_report


def get_data_analysis_tools(session_id: str = None):
    """
    Return list of tools for data analysis agent.
    
    Provides two code execution options:
    1. execute_python_code: Local execution for quick analysis
    2. run_code_interpreter: Cloud-based OpenAI Code Interpreter for complex analysis
    3. list_output_files: List files in outputs directory
    """
    return [
        make_execute_python_code(session_id),
        make_run_code_interpreter(session_id),
        make_list_output_files(session_id)
    ]


def get_report_generation_tools(session_id: str = None):
    """Return list of tools for report generation agent."""
    return [
        make_create_maintenance_report(session_id)
    ]