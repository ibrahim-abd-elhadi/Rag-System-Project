from enum import Enum

class VectorDB(str, Enum):
    QDRANT= "QDRANT"

class DistanceMethodEnums(str, Enum):
    COSINE = "cosine"
    DOT = "dot"    

class CollectionResponds(str,Enum):

    COLLECTION_IS_NOT_EXISTED= "THIS COLLEXTION NOT EXISTED"
