from fastapi import APIRouter
from pydantic import BaseModel
from backend.controllers.form_controller import handle_process_text, handle_explain_page, handle_get_schema

router = APIRouter()

class TextRequest(BaseModel):
    text: str

class ExplainRequest(BaseModel):
    page_id: str
    language: str

@router.post("/process-text")
def process_text_route(req: TextRequest):
    return handle_process_text(req)

@router.post("/explain-page")
def explain_page_route(req: ExplainRequest):
    return handle_explain_page(req.page_id, req.language)

@router.get("/form-schema")
def get_schema_route():
    return handle_get_schema()

@router.get("/health")
def health_check():
    return {"status": "ok"}