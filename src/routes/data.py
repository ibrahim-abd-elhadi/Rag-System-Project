from fastapi import APIRouter , Depends , UploadFile ,status, Request
from fastapi.responses import JSONResponse
import os
import aiofiles
from helpers import Settings , get_settings
from controllers import DataController , ProcessController
from models import ResponseSignal
import logging
from .schemas import ProcessRequest
from models import ProjectModel , ChunkModel
from models.db_schemes.data_chunk import DataChunk
from bson.objectid import ObjectId


logs = logging.getLogger('uvicorn.error')

data_router = APIRouter(prefix="/data/v1")

@data_router.post("/upload/{product_id}")
async def upload_file(request:Request, product_id:str,file: UploadFile , 
                      app_settings: Settings = Depends(get_settings)):

    project_model = await ProjectModel.create_instance(
        db_client=request.app.db_client
    )
    project = await project_model.get_or_create_project(project_id=product_id)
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
async def process(app_request:Request ,project_id:str , request:ProcessRequest):

    chunk_size = request.chunk_size
    chunk_overlab= request.overlab_size
    file_id = request.file_id
    do_reset = request.do_reset

    project_model = await ProjectModel.create_instance(
        db_client=app_request.app.db_client
    )

    project_id_in_db = await project_model.get_or_create_project(project_id=project_id)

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


    chunk_file = [
        DataChunk(
            chunk_text=chunk.page_content,
            chunk_metadata=chunk.metadata,
            chunk_order=i+1,
            chunk_project_id= ObjectId(project_id_in_db.id),
        )
        for i, chunk in enumerate(chunks)
    ]

    chunk_model = await ChunkModel.create_instance(
        db_client= app_request.app.db_client
    )

    if do_reset==1:
        deleted= await chunk_model.delete_chunk_by_project_id(
            project_id= ObjectId(project_id_in_db.id)
        )

    chunk_lenth = await chunk_model.insert_many_chunks(chunk_file)

    


    return JSONResponse(
        content={
            "signal": ResponseSignal.PROCESSING_SUCESS,
            "inserted_chunks": chunk_lenth
        }
    )