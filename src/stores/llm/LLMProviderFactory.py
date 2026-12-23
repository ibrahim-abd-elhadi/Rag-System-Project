from .providers import OpenAIProvider ,CohereProvider
from .LLMenums import LLMenums
from helpers import Settings

class LLMFactoryProvider:

    def __init__(self,config:Settings):
        self.config =config

    def create(self,provider:str):
        if provider==LLMenums.OPENAI:
            return OpenAIProvider(
                    api_key=self.config.OPENAI_API_KEY,
                    default_max_output_tokens=self.config.DEFAULT_MAX_OUTPT_TOKENS,
                    default_max_input_characters=self.config.DEFAULT_MAX_INPUT_CHARACTER,
                    default_generation_temperature=self.config.DEFAULT_TEMPERATUER,

                )

        if provider==LLMenums.COHERE:
            return CohereProvider(
                    api_key=self.config.COHERE_API_KEY,
                    default_max_output_tokens=self.config.DEFAULT_MAX_OUTPT_TOKENS,
                    default_max_input_characters=self.config.DEFAULT_MAX_INPUT_CHARACTER,
                    default_generation_temperature=self.config.DEFAULT_TEMPERATUER,

                )
        return None    