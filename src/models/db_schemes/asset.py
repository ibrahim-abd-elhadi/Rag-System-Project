from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime,timezone
from bson.objectid import ObjectId

class Asset(BaseModel):
    id : Optional[ObjectId] =Field(None,alias="_id")
    asset_project_id :ObjectId
    file_name : str = Field(...,min_length=1)
    asset_type: str = Field(...,min_length=1)
    asset_size : int = Field(gt=0,default=None)
    asset_pushed_at : datetime = Field(default=datetime.now(timezone.utc))
    asset_config :dict = Field(gt=0,default=None)


    model_config = ConfigDict(arbitrary_types_allowed=True)

    @classmethod
    def get_indexes(cls):
        return [
            {
                "key":[
                    ("asset_project_id",1)
                ],
                "name":"asset_project_id_index_1",
                "unique": False
            },
            {
                "key":[
                    ("asset_project_id",1),
                    ("file_name",1)
                ],
                "name":"file_name_project_id_index",
                "unique":True
            }
        ]