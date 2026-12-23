from pydantic import BaseModel
from typing import Optional

class PushRequest(BaseModel):

    do_reset: Optional[int] =0

class SearchRequest(BaseModel):
    text:str
    limit:Optional[int] =5

class QueryRequest(BaseModel):
    query:str    
    max_output_tokens: Optional[int]=1000
    Temperature: Optional[float] =0.1
    limit:Optional[int] = 5
