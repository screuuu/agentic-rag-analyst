from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.file_service import process_file 
from app.services.vector_store import add_chunks_to_vector_store, list_unique_files, delete_from_vector_store
from app.services.chat_service import generate_response
from app.services.data_service import get_chart_data 
from pydantic import BaseModel
from typing import Optional
import os
import shutil

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    # 1. Validate File Extension
    allowed_extensions = [".pdf", ".docx", ".txt", ".xlsx", ".xls"]
    filename = file.filename.lower()
    
    if not any(filename.endswith(ext) for ext in allowed_extensions):
        raise HTTPException(status_code=400, detail=f"File type not supported. Allowed: {allowed_extensions}")
    
    try:
        # 2. SAVE THE FILE TO DISK (Critical for Visualization)
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        
        # We read the file bytes once
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Reset the file cursor so the next function can read it too
        file.file.seek(0)
        
        # 3. Process File (Extract Text for Chat)
        chunks = await process_file(file)
        
        # 4. Prepare Metadata (We now add 'file_path' so we can find it later!)
        metadatas = [{"source": file.filename, "file_path": file_path} for _ in chunks]
        
        # 5. Embed and Store
        await add_chunks_to_vector_store(chunks, metadatas)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
        
    return {
        "status": "Success",
        "filename": file.filename,
        "chunks_stored": len(chunks),
        "message": "Document processed and saved for analysis!"
    }


@router.get("/files")
async def get_files():
    files = list_unique_files()
    return {"files": files}


# Create a data model for the request
class ChatRequest(BaseModel):
    question: str
    source: Optional[str] = None
    web_search: bool = False  


@router.post("/chat")
async def chat_with_document(request: ChatRequest):
    try:
        # Pass the web_search flag to the service
        result = await generate_response(
            request.question, 
            request.source, 
            request.web_search # <--- Pass it here
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@router.get("/inspect")
async def inspect_database():
    try:
        data = inspect_collection()
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@router.get("/visualize/{filename}")
async def visualize_file(filename: str):
    try:
        data = get_chart_data(filename)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.delete("/delete/{filename}")
async def delete_document(filename: str):
    # 1. Delete from Vector Store (The Brain)
    success = delete_from_vector_store(filename)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete from vector database.")
    
    # 2. Delete from Disk (The File System)
    file_path = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception as e:
            # We log this but don't fail the request since the DB is already clean
            print(f"Error deleting file from disk: {e}")
    
    return {"status": "Success", "message": f"{filename} has been deleted."}