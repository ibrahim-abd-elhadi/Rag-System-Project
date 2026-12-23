from fastapi import  FastAPI
from routes import base , data, nlp
from motor.motor_asyncio import AsyncIOMotorClient
from helpers import get_settings
from contextlib import asynccontextmanager
from stores.llm import LLMFactoryProvider
from stores.VectorDB import VectorDBProviderFactory
from stores.llm.templates.template_parser import TemplateParser


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings =get_settings()

    app.mongo_conn = AsyncIOMotorClient(settings.MONGODB_URL)
    app.db_client = app.mongo_conn[settings.MONGODB_DATABASE]

    llm_factory_provider= LLMFactoryProvider(settings)
    #generation client
    app.generation_client = llm_factory_provider.create(provider=settings.GENERATION_BACKEND)
    app.generation_client.set_generation_model(model_id=settings.GENERATION_MODE_ID)

    #embedding client
    app.embedding_client= llm_factory_provider.create(provider=settings.EMBEDDING_BACKEND)
    app.embedding_client.set_embedding_model(model_id=settings.EMBEDDING_MODEL_ID,
                                             embedding_size=settings.EMBEDDING_MODEL_SIZE)

    vectordb_factory_provider= VectorDBProviderFactory(config=settings)
    app.vectordb_client= vectordb_factory_provider.create(provider=settings.VECTORDB_PROVIDER,db_path=settings.VECTORDB_PATH)

    app.vectordb_client.connect()

    app.template_parser = TemplateParser(language=settings.PRIMARY_LANGUAGE ,defaulf_language=settings.DEFAULT_LANGUAGE)
    


    yield
    app.mongo_conn.close()  
    app.vectordb_client.disconnect()


app=FastAPI(lifespan=lifespan)
app.include_router(base.base_router)
app.include_router(data.data_router)
app.include_router(nlp.nlp_app)
