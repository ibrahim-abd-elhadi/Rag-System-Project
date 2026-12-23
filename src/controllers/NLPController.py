from .BaseController import BaseController
from models.db_schemes import Project, DataChunk
from typing import List
from stores.llm import DocumentTypeEnum
import json


class NLPController(BaseController):

    def __init__(self, generation_client,embedding_client,vectordb_client,
                 template_parser=None):
        super().__init__()

        self.generation_client = generation_client
        self.embedding_client = embedding_client
        self.vectordb_client = vectordb_client
        self.template_parser = template_parser

    def create_collection(self, project_id:str):
        return f"collection_{project_id}".strip()

    def reset_vectordb_collection(self, project:Project):

        collection_name= self.create_collection(project_id=project.project_id)
        return self.vectordb_client.delete_collection(collection_name= collection_name)

    def get_vectordb_collection_info(self, project:Project):
        collection_name = self.create_collection(project_id=project.project_id)
        return self.vectordb_client.get_collection_info(collection_name=collection_name)
           

    def index_into_vectordb(self,project:Project , chunks:List[DataChunk],
                            do_reset:bool=False,):

        if not chunks:
            return False
        #get collection name
        collection_name = self.create_collection(project_id=project.project_id)

        # manage required items
        chunks_text = []
        chunks_metadata = []
        vectors = []

        for chunk in chunks:
            chunks_text.append(chunk.chunk_text)
            chunks_metadata.append(chunk.chunk_metadata)
            vectors.append(
                self.embedding_client.embedd_text(
                    text=chunk.chunk_text,
                    document_type=DocumentTypeEnum.DOCUMENT,
                )
            )

        #create collection if not exist:
        collection = self.vectordb_client.create_collection(
            collection_name=collection_name,
            embedding_size=self.embedding_client.embedding_size ,
            do_reset=do_reset
        )

        if not collection:
            raise RuntimeError(f"Failed to create or retrieve collection: {collection_name}")



        return self.vectordb_client.insert_many(
                collection_name=collection_name,
                text=chunks_text,
                vector=vectors,
                metadata=chunks_metadata,
            )

    def search_text(self,project:Project ,text:str,limit:int=5):
        collection_name = self.create_collection(project_id=project.project_id)

        vector= self.embedding_client.embedd_text(
                text=text,
                document_type=DocumentTypeEnum.QUERY,
            )


        results =self.vectordb_client.search_by_vector( collection_name=collection_name, 
                                                     vector=vector,
                                                    limit=limit)
        if not results:
            return False

        return results

    def answer_rag_questions(
        self,
        project: Project,
        query: str,
        limit: int = 5,
    ):
        rag_answers = self.search_text(
            project=project,
            text=query,
            limit=limit,
        )

        rag_answers = [
            answer.text
            for answer in rag_answers
        ]

        if not rag_answers:
            return None

        system_prompt = self.template_parser.get(
            key="System_prompt",
            group="rag",
        )

        documents_prompt = "\n\n".join([
            self.template_parser.get(
                key="Document_Prompt",
                group="rag",
                vars={"doc_num": num + 1, "chunk_text": chunk},
            )
            for num, chunk in enumerate(rag_answers)
        ])

        footer_prompt = self.template_parser.get(
            key="Footer_Prompt",
            group="rag",
            vars={"query": query},
        )

        chat_history = [
            self.generation_client.construct_prompt(
                prompt=system_prompt,
                role=self.generation_client.enums.SYSTEM,
            )
        ]

        user_prompt = "\n\n".join([documents_prompt, footer_prompt])

        response = self.generation_client.generate_text(
            prompt=user_prompt,
            chat_history=chat_history,
        )
        if not response:
            return None

        return response , user_prompt , chat_history