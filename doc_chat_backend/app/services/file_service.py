from fastapi import UploadFile
from pypdf import PdfReader
from docx import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
import pandas as pd  # <--- Import Pandas
import io

async def process_file(file: UploadFile):
    """
    Router function: Detects file type, extracts text, and chunks it.
    """
    filename = file.filename.lower()
    content = ""
    
    # 1. READ CONTENT based on file type
    if filename.endswith(".pdf"):
        content = await _read_pdf(file)
    elif filename.endswith(".docx"):
        content = await _read_docx(file)
    elif filename.endswith(".txt"):
        content = await _read_txt(file)
    elif filename.endswith(".xlsx") or filename.endswith(".xls"):  # <--- Add Excel Support
        content = await _read_excel(file)
    else:
        raise ValueError("Unsupported file type")
        
    # 2. CHUNK CONTENT (Common for all types)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_text(content)
    
    return chunks

# --- Helper Functions ---

async def _read_pdf(file: UploadFile) -> str:
    text = ""
    pdf_reader = PdfReader(file.file)
    for page in pdf_reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text

async def _read_docx(file: UploadFile) -> str:
    # Read the file into memory
    content = await file.read()
    # Load it into python-docx
    doc = Document(io.BytesIO(content))
    
    text = []   
    for paragraph in doc.paragraphs:
        text.append(paragraph.text)
    return "\n".join(text)

async def _read_txt(file: UploadFile) -> str:
    content = await file.read()
    # Decode bytes to string (assuming UTF-8)
    return content.decode("utf-8")

async def _read_excel(file: UploadFile) -> str:
    """
    Reads an Excel file and converts each row into a narrative string.
    Example: "Row 1: Name: John, Age: 30, Dept: Sales"
    """
    content = await file.read()
    df = pd.read_excel(io.BytesIO(content))
    
    # Clean data: remove empty cells/rows to save space
    df = df.dropna(how='all') 
    
    text_output = []
    
    # Iterate over rows and convert to text
    # This creates a format like: "Column1: Value1, Column2: Value2..."
    for index, row in df.iterrows():
        row_str = ", ".join([f"{col}: {str(val)}" for col, val in row.items() if pd.notna(val)])
        text_output.append(f"Row {index + 1}: {row_str}")
        
    return "\n".join(text_output)