import os
from typing import Literal

from api.ai.llms import get_openai_llm
from api.ai.schemas import EmailmessageSchema
from langchain_core.messages import HumanMessage, SystemMessage


def _structured_output_method() -> Literal["function_calling", "json_mode", "json_schema"]:
    """OpenAI-compatible gateways (e.g. Docker model-runner, Ollama) often reject json_schema bodies."""
    explicit = os.environ.get("OPENAI_STRUCTURED_OUTPUT_METHOD", "").strip().lower()
    if explicit in ("function_calling", "json_mode", "json_schema"):
        return explicit  # type: ignore[return-value]
    base = (
        os.environ.get("OPENAI_BASE_URL") or os.environ.get("OPEN_BASE_URL") or ""
    ).strip()
    return "function_calling" if base else "json_schema"


def generate_email_message(query: str) -> EmailmessageSchema:
    llm_base = get_openai_llm()
    llm = llm_base.with_structured_output(
        EmailmessageSchema, method=_structured_output_method()
    )

    messages = [
        SystemMessage(
            content="You are a helpful assistant for research & composing plaintext emails. Do not use markdown in your response only plaintext",
        ),
        HumanMessage(content=f"{query}.Do not use markdown in your response only plaintext"),
    ]
    response = llm.invoke(messages)
    return response


if __name__ == "__main__":
    # Simple manual test
    print(generate_email_message("Give me a summary of why it is good to go outside"))