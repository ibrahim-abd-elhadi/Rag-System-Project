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

    def generate_andom_string(self, length:int = 12):
        return "".join(random.choices(string.ascii_lowercase + string.digits,k=length))    