from .BaseController import BaseController
from .ProjectController import ProjectController
import os
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from models import ProcessingEnum

class ProcessController(BaseController):

    def __init__(self, project_id:str):
        super().__init__()
        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(self.project_id)

    def get_file_extension(self, file_id:str):
        return os.path.splitext(file_id)[-1]

    def get_file_loader(self,file_id:str):

        file_ext = self.get_file_extension(file_id= file_id)
        file_path = os.path.join(
            self.project_path,
            file_id
        )

        if os.path.exists(file_path):

            if file_ext == ProcessingEnum.TXT:
                return TextLoader(file_path, encoding="utf-8")

            if file_ext == ProcessingEnum.PDF:
                return PyMuPDFLoader(file_path)

        return None

    def get_file_content(self ,file_id):

        loader =self.get_file_loader(file_id=file_id)
        if loader is not None:
            return loader.load()
        return None

    def get_chunks(self, file_id:str , file_content:list, 
                   chunk_size:int=100, chunk_overlap:int=20):
        text_spliter = RecursiveCharacterTextSplitter(
            chunk_size =chunk_size,
            chunk_overlap =chunk_overlap,
            length_function =len
        )

        file_content_text = [
            rec.page_content for rec in file_content
        ]

        file_content_metadata = [
            rec.metadata for rec in file_content
        ]

        chunks = text_spliter.create_documents(
            file_content_text,
            metadatas=file_content_metadata
        )

        return chunks
        