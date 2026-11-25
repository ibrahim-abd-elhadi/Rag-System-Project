from fastapi import APIRouter , Depends , UploadFile ,status
from fastapi.responses import JSONResponse
import os
import aiofiles
from helpers import Settings , get_settings
from controllers import DataController , ProcessController
from models import ResponseSignal
import logging
from .schemas import ProcessRequest

logs = logging.getLogger('uvicorn.error')

data_router = APIRouter(prefix="/data/v1")

@data_router.post("/upload/{product_id}")
async def upload_file(product_id:str,file: UploadFile , 
                      app_settings: Settings = Depends(get_settings)):
    
    is_valid , result = DataController().validate_uploaded_file(file=file)
    if not is_valid:
        return JSONResponse(
                status_code= status.HTTP_400_BAD_REQUEST,
                content={
                    "signal":result
                }
        )

    
    project_path, key_file_name = DataController().get_unique_filepath(
        original_file_name=file.filename,
        project_id=product_id)

    try:
        async with aiofiles.open(project_path,"wb") as f:
            while chunk:= await file.read(app_settings.MAXIMUM_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:
        logs.error(f"while uploading message: {e}")
        return JSONResponse(
                        status_code= status.HTTP_400_BAD_REQUEST,
                        content={
                            "signal":result
                        }
                )

    return {
        "signal": ResponseSignal.FILE_SUCCESSFULLY_UPLOADED,
        "file_name": key_file_name

    }        

@data_router.post("/process/{project_id}")
async def process(project_id:str , request:ProcessRequest):

    chunk_size = request.chunk_size
    chunk_overlab= request.overlab_size
    file_id = request.file_id

    process_control = ProcessController(project_id=project_id)
    
    file_content= process_control.get_file_content(file_id=file_id)

    chunks=process_control.get_chunks(file_id=file_id,file_content=file_content,
                                      chunk_size=chunk_size,
                                      chunk_overlap=chunk_overlab
                                      )

    if chunks is None or len(chunks) ==0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content= ResponseSignal.PROCESSING_FAILED
        )
    return chunks