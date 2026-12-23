from pydantic import BaseModel,Field,ConfigDict,BeforeValidator
from bson.objectid import ObjectId
from typing_extensions import Annotated
from typing import Optional

PyObjectId = Annotated[str, BeforeValidator(str)]
class DataChunk(BaseModel):

    id : Optional[PyObjectId]=Field(default=None,alias="_id")
    chunk_text : str =Field(...,min_length=1)
    chunk_metadata :dict
    chunk_order : int =Field(...,gt=0)
    chunk_project_id : ObjectId
    chunk_asset_id: ObjectId


    model_config = ConfigDict(
        arbitrary_types_allowed = True)

    @classmethod
    def get_indexes(cls):
        return [
            {
                "key":[
                    ("chunk_project_id",1)
                ],
                "name":"chunk_project_id_index_1",
                "unique":False
            }
        ]


class RetrivedDocument(BaseModel):
    text:str
    score:float