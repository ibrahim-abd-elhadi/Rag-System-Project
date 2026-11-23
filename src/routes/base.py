from fastapi import APIRouter, Depends
from helpers import get_settings,Settings
import os

base_router= APIRouter(
    prefix="/app/v1"
)

@base_router.get("/")
async def welcome(app_settings: Settings = Depends(get_settings)):
    app_name = app_settings.APP_NAME
    app_version= app_settings.APP_VERSION
    return {
        "App_name":app_name,
        "App_version":app_version

    }