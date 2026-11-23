from .BaseController import BaseController
from fastapi import UploadFile
from models import ResponseSignal
import re,os
from .ProjectController import ProjectController
class DataController(BaseController):

    def __init__(self):
        super().__init__()
        self.size_scale = 1024*1024

    def validate_uploaded_file(self, file:UploadFile):

        if file.content_type not in self.get_settings.FILE_ALLOWED_EXTENSIONS:
            return False, ResponseSignal.FILE_TYPE_NOT_SUPPORTED   

        if file.size > self.get_settings.FILE_MAXIMUM_SIZE*self.size_scale:
            return False, ResponseSignal.FILE_SIZE_EXCEEDED

        return True , ResponseSignal.FILE_SUCCESSFULLY_VALIDATED.value

    def get_unique_filepath(self , original_file_name:str , project_id):

        file_dir_path = ProjectController().get_project_path(project_id=project_id)
        clean_file_name=self.cleaned_file_name(original_file_name=original_file_name)
        random_string = self.generate_andom_string()
        full_file_name = os.path.join(
            file_dir_path,
            random_string+"_"+clean_file_name
            
        )
        while os.path.exists(full_file_name):
            random_string = self.generate_andom_string()
            full_file_name = os.path.join(
                        file_dir_path,
                        random_string,
                        "_",
                        clean_file_name
                    )
        return full_file_name, (random_string+"_"+clean_file_name)

    def cleaned_file_name(self , original_file_name:str):
        cleaned_name = re.sub(r'[^\w.]','',original_file_name.strip())
        return cleaned_name        