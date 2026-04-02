import mimetypes
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.routes.form_routes import router
import logging
import os

# Explicitly register mimetypes for Windows consistency
mimetypes.add_type('application/javascript', '.js')
mimetypes.add_type('text/css', '.css')

if not os.path.exists('logs'):
    os.makedirs('logs')
logging.basicConfig(filename='logs/app.log', level=logging.INFO)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

# Mount frontend
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")