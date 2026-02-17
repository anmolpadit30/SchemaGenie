import os
import uuid
import shutil
import json
from typing import List, Dict
from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from main import process_file_headers

app = FastAPI()

INPUT_DIR = "files/input_files"
OUTPUT_DIR = "files/output_files"

# Ensure directories exist
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Store processing status in memory
job_status: Dict[str, Dict[str, str]] = {}

def parse_headers(headers_str: str) -> List[str]:
    """Parses headers from comma/semicolon separated string or JSON array."""
    headers_str = headers_str.strip()
    # Try parsing as JSON array
    if headers_str.startswith("[") and headers_str.endswith("]"):
        try:
            return json.loads(headers_str)
        except json.JSONDecodeError:
            pass 
    
    # Fallback to delimiter splitting
    delimiter = ";" if ";" in headers_str else ","
    return [h.strip().strip('"').strip("'") for h in headers_str.split(delimiter) if h.strip()]

def process_file_wrapper(original_name: str, file_uuid: str, input_path: str, output_path: str, required_headers: List[str]):
    """Wrapper to handle processing status updates."""
    try:
        job_status[file_uuid]["status"] = "processing"
        job_status[file_uuid]["file_name"] = original_name
        process_file_headers(input_path, output_path, required_headers)
        job_status[file_uuid]["status"] = "completed"
    except Exception as e:
        print(f"Error processing {file_uuid}: {e}")
        job_status[file_uuid]["status"] = "failed"

@app.post("/upload")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    headers: str = Form(...)
):
    # Generate UUID for the file
    file_uuid = str(uuid.uuid4())
    
    # Determine extension (default to .csv if missing)
    original_name, ext = os.path.splitext(file.filename)
    if not ext:
        ext = ".csv"
        
    input_filename = f"{file_uuid}{ext}"
    input_path = os.path.join(INPUT_DIR, input_filename)
    
    # Save the uploaded file
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Parse headers configuration
    required_headers = parse_headers(headers)
    
    # Define output path
    output_filename = f"{file_uuid}.csv"
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    
    # Add background task to process the file
    job_status[file_uuid] = {
        "status": "pending",
        "file_name": original_name
    }
    background_tasks.add_task(process_file_wrapper, original_name, file_uuid, input_path, output_path, required_headers)
    
    return {"file_key": file_uuid, "message": "File uploaded and processing started"}

@app.get("/download")
async def download_file(file_key: str):
    output_filename = f"{file_key}.csv"
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    
    if os.path.exists(output_path):
        return FileResponse(output_path, media_type='text/csv', filename=f"mapped_{output_filename}")
    
    return JSONResponse(status_code=404, content={"message": "File not found or processing not complete"})

@app.get("/status/{file_key}")
async def get_status(file_key: str):
    status = job_status.get(file_key)
    
    # Fallback: Check if file exists on disk (in case of server restart)
    if status is None:
        output_path = os.path.join(OUTPUT_DIR, f"{file_key}.csv")
        if os.path.exists(output_path):
            status = "completed"
    
    if status:
        return {"file_key": file_key, "status": status}
        
    return JSONResponse(status_code=404, content={"message": "File key not found"})