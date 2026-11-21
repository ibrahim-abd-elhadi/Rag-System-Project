from fastapi import APIRouter
import os

base_router= APIRouter(
    prefix="/app/v1"
)
app_name = os.getenv("APP_NAME")
app_version= os.getenv("APP_VERSION")
@base_router.get("/")
async def welcome():
    return {
        "App_name":app_name,
        "App_version":app_version

    }