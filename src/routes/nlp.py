from fastapi import APIRouter, status, Request
from fastapi.responses import JSONResponse
import logging
from .schemas.nlp import PushRequest, SearchRequest, QueryRequest
from models import ProjectModel
from controllers import NLPController
from models import ChunkModel,ResponseSignal


logger = logging.getLogger("uvicorn.error")

nlp_app =APIRouter(
    prefix="/api/v1/nlp",
    tags=["api_v1","nlp"]
)

@nlp_app.post("/index/push/{project_id}")
async def index_project(request:Request,project_id:str,push_request:PushRequest):

    project_model = await ProjectModel.create_instance(db_client=request.app.db_client)
    project= await project_model.get_or_create_project(project_id=project_id)

    chunk_model = await ChunkModel.create_instance(db_client=request.app.db_client)

    nlp_controller = NLPController(
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        vectordb_client=request.app.vectordb_client
    )

    has_records = True
    page_no = 1
    inserted_items_count = 0

    try:
        while has_records:

            records= await chunk_model.get_chunks_by_project_id(project_id=str(project.id),
                                                                page=page_no)
            
            if not records:
                has_records =False
                break


            is_inserted = nlp_controller.index_into_vectordb(
                    project=project,
                    chunks=records,
                    do_reset=push_request.do_reset,
                )

            if not is_inserted:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"signal": ResponseSignal.ERROR_INSERTING_IN_VECTORDB_CLIENT.value},
                )
            
            page_no += 1
            inserted_items_count += len(records)
            
    except Exception as e:
        logger.error(f"error while index in vectordb client:{e}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal":ResponseSignal.ERROR_INSERTING_IN_VECTORB_CLIENT
            }
        ) 

    return JSONResponse(
        content= {
            "signal":ResponseSignal.SUCCESS_INSERTING_IN_VECTORDB_CLIENT,
            "inserted_items_count": inserted_items_count,
        }
    )   

@nlp_app.get("/index/info/{project_id}")
async def get_project_index_info(request:Request,project_id:str):
    project_model = await ProjectModel.create_instance(db_client=request.app.db_client)
    project= await project_model.get_or_create_project(project_id=project_id)

    nlp_controller = NLPController(
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        vectordb_client=request.app.vectordb_client
    )

    info= nlp_controller.get_vectordb_collection_info(project=project)

    if not info:return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal":"no founded info"
            }
        ) 

    return JSONResponse(
        content={
            "signal":"success",
            "info":info
            })


@nlp_app.post("/index/search/{project_id}")
async def search_index(request:Request,project_id:str,search_request:SearchRequest):
    project_model = await ProjectModel.create_instance(db_client=request.app.db_client)
    project= await project_model.get_or_create_project(project_id=project_id)

    nlp_controller = NLPController(
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        vectordb_client=request.app.vectordb_client,
        template_parser= request.app.template_parser
    )

    
    result = nlp_controller.search_text(
            project=project,
            text=search_request.text,
            limit=search_request.limit
        )

    if not result or len(result) ==0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal":ResponseSignal.ERROR_GETTING_INFO
            }
        )

    

    return JSONResponse(
        content= {
            "signal": ResponseSignal.SUCCESSFUL_INFO_RETRIVAL,
            "results": [res.dict() for res in result]
        
    })


@nlp_app.post("/index/answer/{project_id}")
async def answer(request:Request,project_id:str,query_request:QueryRequest):
    
    project_model = await ProjectModel.create_instance(db_client=request.app.db_client)

    project= await project_model.get_or_create_project(project_id=project_id)

    nlp_controller = NLPController(
            generation_client=request.app.generation_client,
            embedding_client=request.app.embedding_client,
            vectordb_client=request.app.vectordb_client,
            template_parser= request.app.template_parser
        )

    
    response = nlp_controller.answer_rag_questions(project=project,
                                        query=query_request.query,
                                        limit=query_request.limit)

    if not response or len(response)==0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal":ResponseSignal.ERROR_GENRATING_RESPONSE,
            }
        )

    return JSONResponse(
        content={
            "signal":ResponseSignal.SUCCESSFUL_RESPONDING,
            "response":response
        }
    )
