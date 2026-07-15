from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.assistant import AssistantAsk, AssistantAnswer
from app.services.assistant_service import AssistantService

router = APIRouter()


@router.post("/ask", response_model=AssistantAnswer)
def ask_assistant(payload: AssistantAsk, db: Session = Depends(get_db)):
    return AssistantService(db).ask(payload.message)
