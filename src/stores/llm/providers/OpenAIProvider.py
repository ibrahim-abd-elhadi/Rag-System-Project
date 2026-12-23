from ..LLMinterface import LLMinterface
from openai import OpenAI
from ...llm import OpenAIenmu
import logging

class OpenAIProvider(LLMinterface):

    def __init__(self, api_key:str,api_url:str=None,
                    default_max_output_tokens:int=1000,
                    default_max_input_characters:int=1000, 
                    default_generation_temperature:float=0.1,):

        self.api_key = api_key
        self.api_url = api_url
        self.default_max_output_tokens= default_max_output_tokens
        self.default_max_input_characters= default_max_input_characters
        self.default_generation_temperature= default_generation_temperature


        self.generation_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None


        self.client = OpenAI(api_key=self.api_key,base_url=self.api_url)

        self.logger = logging.getLogger(__name__)
        self.enums =OpenAIenmu


    def process_text(self, text:str):
        return text[:self.default_max_input_characters].strip()


    def set_generation_model(self,model_id:str):
        self.generation_model_id = model_id

    
    def set_embedding_model(self,model_id:str,embedding_size:int):
        self.embedding_model_id = model_id
        self.embedding_size=embedding_size

    
    def generate_text(self,prompt:str,chat_history:list=None,max_output_tokens:int=1000,
                      Temperature:float =None):

        if not self.client:
            self.logger.error("openai clien is not set")
            return None

        
        if not self.generation_model_id:
            self.logger.error("generation_model_id is not set")
            return None

        max_output_tokens = max_output_tokens if max_output_tokens else self.default_max_output_tokens
        Temperature = Temperature if Temperature else self.default_generation_temperature

        chat_history = list(chat_history) if chat_history is not None else []
        chat_history.append(self.construct_prompt(prompt=prompt,role=OpenAIenmu.USER))
        response = self.client.chat.completions.create(
            model= self.generation_model_id,
            messages=chat_history,
            max_tokens=max_output_tokens,
            temperature=Temperature
        )
        if not response or not response.choices or len(response.choices)==0 or not response.choices[0].message:
            self.logger.error("empty response")
            return None
        

        return response.choices[0].message.content

    
    def embedd_text(self, text:str ,document_type:str):
        if not self.client:
            self.logger.error("openai api client is not set")
            return None
        
        if not self.embedding_model_id:
            self.logger.error("embedding_model_id is not set")
            return None

        response = self.client.embeddings.create(
            model=self.embedding_model_id,
            input=text,
            document_type=document_type
        )

        if not response or not response.data or len(response.data) ==0 or not response.data[0].embedding:
            self.logger.error("empty response")
            return None

        return response.data[0].embedding    


    
    def construct_prompt(self, prompt:str, role:str):
        return {
            "role":role,
            "content":self.process_text(prompt)
        }