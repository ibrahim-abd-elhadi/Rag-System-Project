from pydantic import BaseModel , Field, field_validator, ConfigDict,BeforeValidator
from typing import Optional
from typing_extensions import Annotated
from bson.objectid import ObjectId


PyObjectId = Annotated[str, BeforeValidator(str)]

class Project(BaseModel):
    id:Optional[PyObjectId] = Field(default=None,alias="_id")
    project_id :str = Field(...,min_length=1)

    @field_validator('project_id')
    @classmethod
    def validate_project_id(cls, value:str):
        if not value.isalnum():
            raise ValueError('project_id must be alphanumeric')

        return value


    model_config = ConfigDict(
        arbitrary_types_allowed = True,
        populate_by_name=True,
        )

    @classmethod
    def get_indexes(cls):
        return [
            {
                "key":[
                    ("project_id",1)
                ],
                "name":"project_id_index_1",
                "unique": True
            }
        ]