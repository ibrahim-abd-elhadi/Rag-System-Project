from enum import Enum

class ResponseSignal(str,Enum):

    FILE_SUCCESSFULLY_UPLOADED = "file uploaded seccessfully"
    FILE_FAILED_UPLOADED = "file failed uploaded"
    FILE_SUCCESSFULLY_VALIDATED = "FILE SUCCESSFULLY VALIDATED"
    FILE_FAILED_VALIDATION = "FILE FAILED VALIDATION"
    FILE_TYPE_NOT_SUPPORTED = "FILE TYPE NOT SUPPORTED"
    FILE_SIZE_EXCEEDED ="FILE SIZE EXCEEDED"
    PROCESSING_FAILED = "processing failed try again later"
    PROCESSING_SUCESS = "processing success"
    INVALID_OBJECT_ID= "this file id is not valid"
    ERROR_NO_FILES_FOUNDED = "there are no files founded on this project"
    