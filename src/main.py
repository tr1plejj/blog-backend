from fastapi import FastAPI
from src.routers.v1 import router as router_v1

app = FastAPI()
app.include_router(router_v1)
