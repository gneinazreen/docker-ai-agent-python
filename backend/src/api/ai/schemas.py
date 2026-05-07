import os

from pydantic import BaseModel, Field


class EmailmessageSchema(BaseModel):
    subject:str
    contents:str
    invalid_request: bool | None = Field(default=False)

class SupervisorMessageSchema(BaseModel):
    content:str