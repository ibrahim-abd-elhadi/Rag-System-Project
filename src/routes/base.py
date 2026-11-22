from fastapi import APIRouter
import os

base_router= APIRouter(
    prefix="/app/v1"
)

@base_router.get("/")
async def welcome():
    app_name = os.getenv("APP_NAME")
    app_version= os.getenv("APP_VERSION")
    return {
        "App_name":app_name,
        "App_version":app_version

    }