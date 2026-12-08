from providers import QdrantDBProvider
from helpers import Settings
from VectorDBEnums import VectorDB
from ...controllers import BaseController

class VectorDBProviderFactory():

    def __init__(self,config:Settings):

        self.config = config
        self.base_controller = BaseController()

    def create(self,provider:str ,db_path:str):

        if provider == VectorDB.QDRANT:
            db_path = self.base_controller.generate_vector_db_path(db_name=self.config.VECTORDB_PATH)
            return QdrantDBProvider(db_path=db_path,
                                    distance_method=self.config.DISTANCE_METHOD)
        else:
            return None