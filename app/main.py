from fastapi import FastAPI

from app.errors import register_exception_handlers
from app.routers.weather import router as weather_router


app = FastAPI(title="FastAPI Weather API")
register_exception_handlers(app)
app.include_router(weather_router)
