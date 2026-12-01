from .BaseDataModel import BaseDataModel
from .db_schemes import Asset
from .enums.DataBaseEnum import DataBaseEnum
from bson.objectid import ObjectId

class AssetModel(BaseDataModel):

    def __init__(self,db_client:object):

        super().__init__(db_client=db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_ASSET_NAME]

    @classmethod
    async def create_instance(cls,db_client:object):
        instance= cls(db_client)
        await instance.init_collection()
        return instance


    async def init_collection(self):

        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_ASSET_NAME not in all_collections:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_ASSET_NAME]
        indexes = Asset.get_indexes()
        for index in indexes:
            self.collection.create_index(
                index["key"],
                name= index["name"],
                unique= index["unique"]
            )    

    async def create_asset(self , asset:Asset):
        result  = await self.collection.insert_one(asset.model_dump(
            by_alias=True,exclude_none=True
        ))
        asset.id = result.inserted_id
        return asset

    async def get_all_assets(self , project_id:str,asset_type:str):

        assets= await self.collection.find({
            "asset_project_id":ObjectId(project_id),
            "asset_type":asset_type,
        }).to_list(length=None)

        return [
            Asset(**asset)
            for asset in assets
        ]

    async def get_asset_by_id(self,asset_id:str,project_id:str):
        asset =  await self.collection.find_one({
            "_id":asset_id,
            "asset_project_id":project_id
        })

        if asset is not None:
            return Asset(**asset)

        return None
            
    

        

