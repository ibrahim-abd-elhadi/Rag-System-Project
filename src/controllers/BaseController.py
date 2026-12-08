from helpers import Settings ,get_settings
import os ,string ,random

class BaseController:

    def __init__(self):
        self.get_settings = get_settings()
        self.dir_name = os.path.dirname(os.path.dirname(__file__))
        self.file_path = os.path.join(
            self.dir_name,
            "assets",
            "files"
        )

        self.db_path = os.path.join(
                 self.dir_name_path,
                 "assets"
                 "vectordb",
            )

    def generate_andom_string(self, length:int = 12):
        return "".join(random.choices(string.ascii_lowercase + string.digits,k=length))

    def generate_vector_db_path(self,db_name:str):
            dir_path= os.path.join(
                 self.db_path,
                 db_name
            )
            if not os.path.exists(dir_path):
                 os.makedirs(dir_path)
            return dir_path     