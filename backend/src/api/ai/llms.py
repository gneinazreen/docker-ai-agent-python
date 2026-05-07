import os

# from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

# class Emailmessage(BaseModel):
#     subject:str
#     contents:str
#     invalid_request: bool | None = Field(default=False)

OPENAI_BASE_URL = (
    os.environ.get("OPENAI_BASE_URL") or os.environ.get("OPEN_BASE_URL") or None
)
OPENAI_MODEL_NAME = os.environ.get("OPENAI_MODEL_NAME") or "gpt-4o-mini"
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
def _default_temperature() -> float:
    raw = os.environ.get("OPENAI_TEMPERATURE")
    if raw is None or not str(raw).strip():
        return 0.2
    return float(raw)


if not OPENAI_API_KEY:
    raise NotImplementedError("`OPENAI_API_KEY` is required")


def get_openai_llm():
    openai_params = {
        "model": OPENAI_MODEL_NAME,
        "api_key": OPENAI_API_KEY,
        "temperature": _default_temperature(),
    }
    if OPENAI_BASE_URL:
        openai_params["base_url"] = OPENAI_BASE_URL
    return ChatOpenAI(**openai_params)
