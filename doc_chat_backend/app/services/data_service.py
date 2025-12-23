import pandas as pd
import os
import json
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.core.config import settings

UPLOAD_DIR = "uploads"

# 1. Setup the AI Analyst
llm = ChatOllama(
    model=settings.LLM_MODEL, 
    format="json", 
    temperature=0,
    base_url=settings.OLLAMA_BASE_URL
)

def get_chart_data(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    if not os.path.exists(file_path):
        raise FileNotFoundError("File not found on server.")
        
    # Load Data (only headers and first 3 rows to save tokens)
    df = pd.read_excel(file_path)
    df_preview = df.head(3).to_string()
    columns = list(df.columns)
    
    # 2. ASK THE LLM: "What should we chart?"
    try:
        # Define the prompt
        parser = JsonOutputParser()
        prompt = PromptTemplate(
            template="""
            You are a Data Analyst. I have a dataset with the following columns: {columns}
            
            Here is a preview of the data:
            {data_preview}
            
            Identify the best columns to visualize in a Bar Chart.
            1. Find a CATEGORICAL column for the X-axis (e.g., Names, Dates, Regions).
            2. Find a NUMERICAL column for the Y-axis (e.g., Sales, Quantity, Score).
            
            Return ONLY a JSON object with keys "x_col" and "y_col".
            Example: {{"x_col": "Region", "y_col": "Total Sales"}}
            """,
            input_variables=["columns", "data_preview"]
        )
        
        # Run the chain
        chain = prompt | llm | parser
        response = chain.invoke({
            "columns": str(columns), 
            "data_preview": df_preview
        })
        
        # Extract the AI's choice
        x_col = response.get("x_col")
        y_col = response.get("y_col")
        
        print(f"AI Decided to chart: {x_col} vs {y_col}") # Debug log
        
    except Exception as e:
        print(f"AI Analysis failed: {e}. Falling back to manual selection.")
        # Fallback logic if AI fails (Safety net)
        x_col, y_col = _manual_fallback(df)

    # 3. Validate the AI's choice
    if x_col not in df.columns or y_col not in df.columns:
        return {"error": f"AI selected invalid columns: {x_col}, {y_col}"}

    # 4. Generate Data
    # Group by X and Sum Y (e.g., Sum of Sales per Region)
    chart_data = df.groupby(x_col)[y_col].sum().reset_index()
    
    return {
        "type": "bar",
        "x_label": x_col,
        "y_label": y_col,
        "data": chart_data.to_dict(orient="list")
    }

def _manual_fallback(df):
    """Simple logic to guess columns if AI fails"""
    x_col = df.select_dtypes(include=['object']).columns[0]
    y_col = df.select_dtypes(include=['number']).columns[0]
    return x_col, y_col