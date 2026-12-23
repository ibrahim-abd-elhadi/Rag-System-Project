from .BaseDataModel import BaseDataModel
from .db_schemes import DataChunk
from .enums.DataBaseEnum import DataBaseEnum
from bson.objectid import ObjectId
from pymongo import InsertOne
from typing import List

class ChunkModel(BaseDataModel):
    def __init__(self , db_client:object):
        super().__init__(db_client=db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME]

    @classmethod
    async def create_instance(cls,db_client:object):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    
    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_CHUNK_NAME not in all_collections:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME]

        indexes = DataChunk.get_indexes()
        for index in indexes:
            self.collection.create_index(
                index["key"],
                name=index["name"],
                unique = index["unique"]
            )

    async def create_chunk(self, chunk:DataChunk):
        result = await self.collection.insert_one(chunk.model_dump(
            by_alias=True , exclude_none=True))
        chunk.id = str(result.inserted_id)
        return chunk

    async def get_chunk(self , chunk_id:str):

        record = await self.collection.find_one({
            "_id":ObjectId(chunk_id)
        })

        if record is None:
            return None

        return DataChunk(**record)

    async def insert_many_chunks(self , chunks:List[DataChunk],batch_size:int =100):

        for i in range(0, len(chunks),batch_size):

            batch = chunks[i:i+batch_size]

            operations =[
                InsertOne(chunk.model_dump(by_alias=True , exclude_none=True))
                for chunk in batch
            ]

            await self.collection.bulk_write(operations)
        return len(chunks)    
   
   
    async def delete_chunk_by_project_id(self,project_id:ObjectId):

        result = await self.collection.delete_many({
            "chunk_project_id":project_id
        })

        return result.deleted_count

    async def get_chunks_by_project_id(self,project_id:str,page:int=1,page_size:int=50):

        if not ObjectId.is_valid(project_id):
            return []

        page = max(1,page)

        cursor = self.collection.find({
            "chunk_project_id":ObjectId(project_id)
        }).skip((page-1)*page_size).limit(page_size)

        chunks_list = []
        async for chunk in cursor:
            chunks_list.append(
                DataChunk(**chunk)
            )

        return chunks_list    



        