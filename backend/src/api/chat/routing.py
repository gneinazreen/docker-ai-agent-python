from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from api.db import get_session
from api.ai.schemas import EmailmessageSchema, SupervisorMessageSchema
from api.ai.services import generate_email_message
from .models import ChatMessagePayload, ChatMessage, ChatMessageListItem
from typing import List
from api.ai.agents import get_supervisor

router = APIRouter()

@router.get("/")
def chat_health():
    return {"status": "ok"}


@router.get("/recent/", response_model=List[ChatMessageListItem])
def chat_list_messages(session: Session = Depends(get_session)):
    query = select(ChatMessage)
    results = session.exec(query).fetchall()[:10]
    return results

# curl -X POST -d '{"message": "Hello world "}' http://localhost:8080/api/chats/
#Invoke-RestMethod -Method Post -Uri "http://localhost:8080/api/chats/" -ContentType "application/json" -Body '{"message":"Hello world"}'
# Invoke-RestMethod -Method Post -Uri "http://localhost:8080/api/chats/" -ContentType "application/json" -Body '{"message":"Give me a summary of why it is good to go outside"}'



@router.post("/", response_model = SupervisorMessageSchema)
def chat_create_message(
    payload:ChatMessagePayload,
    session: Session = Depends(get_session)
):
    data = payload.model_dump()
    print(data)
    obj = ChatMessage.model_validate(data)
    session.add(obj)
    session.commit()
    # session.refresh(obj)
    # response = generate_email_message(payload.message)
    supe = get_supervisor()
    msg_data = {
        "messages": [
            {"role": "user",
            "content":f"{payload.message}"
            }
        ]
    }
    result = supe.invoke(msg_data)
    if not result:
        raise HTTPException(status_code = 400, detail = "Error with supervisor")
    messages = result.get("messages")
    if not messages:
        raise HTTPException(status_code = 400, detail = "Error with supervisor")
    return message[-1]