import os
from string import Template

class TemplateParser:

    def __init__(self,language:str=None ,defaulf_language:str="en"):

        self.defaulf_language= defaulf_language
        self.language= None
        self.dir_path = os.path.dirname(os.path.abspath(__file__))

        self.set_language(language=language)


    def set_language(self,language:str):

        if not language:
            self.language = self.defaulf_language

        language_path = os.path.join(self.dir_path,
                                     "locales",language)
        if not os.path.exists(language_path):
            self.language = self.defaulf_language

        self.language = language 

    def get(self,key:str , group:str , vars:dict={}):

        if not group or not key:
            return None

        targeted_language = self.language
        group_path = os.path.join(self.dir_path,"locales",self.language,f"{group}.py")
        if not os.path.exists(group_path):
            group_path = os.path.join(self.dir_path,"locales",self.defaulf_language,f"{group}.py")
            targeted_language= self.defaulf_language

        if not os.path.exists(group_path):
            return None


        module = __import__(f"stores.llm.templates.locales.{targeted_language}.{group}",fromlist=[group])          

        if not module:
            return None

        
        key_atrr = getattr(module, key)

        if isinstance(key_atrr, Template):
            return key_atrr.safe_substitute(vars or {})

        return key_atrr
        