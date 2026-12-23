from ..LLMinterface import LLMinterface
from ..LLMenums import CohereEnum, DocumentTypeEnum
import cohere as co
import logging


class CohereProvider(LLMinterface):

    def __init__(
        self,
        api_key: str,
        default_max_input_characters: int = 10000,
        default_max_output_tokens: int = 1000,
        default_generation_temperature: float = 0.1,
    ):
        self.api_key = api_key
        self.default_max_input_characters = default_max_input_characters
        self.default_max_output_tokens = default_max_output_tokens
        self.default_temperature = default_generation_temperature

        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None

        self.client = co.Client(api_key=self.api_key)
        self.enums = CohereEnum

        self.logger = logging.getLogger(__name__)
        self.enums = CohereEnum

    def process_text(self, text: str):
        return text[: self.default_max_input_characters].strip()

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def generate_text(
        self,
        prompt: str,
        chat_history: list = None,
        max_output_tokens: int = None,
        Temperature: float = None,
    ):
        if not self.client:
            self.logger.error("client is not set")
            return None

        if not self.generation_model_id:
            self.logger.error("generation model id is not set")
            return None

        max_output_tokens = (
            max_output_tokens if max_output_tokens else self.default_max_output_tokens
        )
        Temperature = (
            Temperature if Temperature is not None else self.default_temperature
        )

        preamble = None
        formatted_history = []
        for msg in chat_history or []:
            if msg.get("role") == CohereEnum.SYSTEM:
                preamble = msg.get("text")
            else:
                formatted_history.append(msg)

        response = self.client.chat(
            model=self.generation_model_id,
            message=self.process_text(prompt),
            chat_history=formatted_history,
            preamble=preamble,
            max_tokens=max_output_tokens,
            temperature=Temperature,
        )

        if not response or not response.text:
            self.logger.error("error while generating message")
            return None

        return response.text

    def embedd_text(self, text: str, document_type: str = None):
        if not self.client:
            self.logger.error("client is not set")
            return None

        if not self.embedding_model_id:
            self.logger.error("embedding model id is not set")
            return None

        input_type = CohereEnum.DOCUMENT
        if document_type == DocumentTypeEnum.QUERY:
            input_type = CohereEnum.QUERY

        response = self.client.embed(
            model=self.embedding_model_id,
            texts=[self.process_text(text)],
            input_type=input_type,
            embedding_types=["float"],
        )

        if (
            not response
            or not response.embeddings
            or not response.embeddings.float
        ):
            self.logger.error("error while embedding")
            return None

        return response.embeddings.float[0]

    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "text": self.process_text(prompt),
        }