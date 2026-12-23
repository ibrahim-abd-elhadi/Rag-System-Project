from ..VectorDBInterface import VectorDBInterface
from qdrant_client import QdrantClient , models
from ..VectorDBEnums import DistanceMethodEnums 
import logging
from typing import List
import uuid
from models.db_schemes import RetrivedDocument

class QdrantDBProvider(VectorDBInterface):

    def __init__(self,db_path:str, distance_method:str):
        
        self.client =None
        self.db_path = db_path
        self.distance_method= distance_method

        if distance_method == DistanceMethodEnums.COSINE:
            self.distance_method = models.Distance.COSINE
        elif distance_method == DistanceMethodEnums.DOT:
            self.distance_method = models.Distance.DOT

        self.logger = logging.getLogger(__name__)        

    
    def connect(self):
        self.client = QdrantClient(path=self.db_path)

    
    def disconnect(self):
        self.client = None

    
    def is_collection_existed(self,collection_name:str) ->bool:

        return self.client.collection_exists(collection_name=collection_name)

    
    def list_all_collections(self)->List:
        return self.client.get_collections().collections

    
    def get_collection_info(self,collection_name:str)->dict:
        if not self.is_collection_existed(collection_name=collection_name):
            self.logger.error(f"this collection is not found{collection_name}")
            return None
        return self.client.get_collection(collection_name=collection_name).model_dump()

    
    def delete_collection(self,collection_name:str):
        if self.is_collection_existed(collection_name=collection_name):
            _ = self.client.delete_collection(collection_name=collection_name)
            return True
        return False

    
    def create_collection(self,collection_name:str,
                            embedding_size:int,
                            do_reset:bool=False):
        if do_reset:
            self.delete_collection(collection_name=collection_name)

        if not self.is_collection_existed(collection_name=collection_name):
            self.client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(size=embedding_size, 
                                            distance=self.distance_method),
            )
            return True
        return False

    
    def insert_one(self, collection_name:str,
                    text:str, vector:list,
                    metadata:dict=None,record_id:str=None):
        if self.is_collection_existed(collection_name):

            point_id = record_id if record_id is not None else str(uuid.uuid4())
            payload = {"text":text , **(metadata or {})}

            try:
                self.client.upsert(
                    collection_name = collection_name,
                    points= [
                        models.PointStruct(
                            id=point_id,
                            payload=payload,
                            vector=vector
                        )

                    ],
                )
                return True
            except Exception as e:
                self.logger.error(f"error while inserting in this collection:{collection_name} as {e}")
                return False
        
        return False
    
    def insert_many(self, collection_name:str,
                    text:list,vector:list,
                    metadata:list=None,record_id:list=None,
                    batch_size:int=50):
        
        if self.is_collection_existed(collection_name=collection_name):

            if metadata is None:
                metadata = [None]*len(text)

            if record_id is None:
                record_id = [str(uuid.uuid4()) for _ in range(len(text))]

            for i in range(0,len(text),batch_size):
                batch_end = i+batch_size
                metdatas = metadata[i:batch_end]
                texts = text[i:batch_end]
                vectors = vector[i:batch_end]
                record_ids=record_id[i:batch_end]

                
                points= [models.PointStruct(
                    id= record_ids[x] if record_ids[x] is not None else str(uuid.uuid4()),
                    vector=vectors[x],
                    payload={
                        "text":texts[x],**(metdatas[x] or {})
                    }
                ) 
                for x in range(len(texts))]

                try:
                    self.client.upsert(
                        collection_name=collection_name,
                        points=points,
                    )
                   
                except Exception as e:
                    self.logger.error(f"error while inserting: {e}")
                    return False    
            return True
        return False
                
                   

    def search_by_vector(self, collection_name: str, vector: list, limit: int):
        if not self.is_collection_existed(collection_name=collection_name):
            self.logger.error("error collection not found")
            return None
        try:
            result = self.client.query_points(
                collection_name=collection_name,
                query=vector,
                limit=limit,
                with_payload=True,
            )
            
            if not result:
                return None

            return [RetrivedDocument(**{
                    "text":item.payload["text"],
                    "score":item.score
                    })
                    for item in result.points]
            
            
        except Exception as e:
            self.logger.error(f"error while searching by vector as {e}")
            return None

  
