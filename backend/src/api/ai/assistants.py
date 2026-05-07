import os

from api.ai.llms import get_openai_llm
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from api.ai.tools import (
    send_mail,
    get_unread_emails,
)

_EMAIL_TOOL_LIST = [send_mail, get_unread_emails]
_TOOL_BY_NAME = {t.name: t for t in _EMAIL_TOOL_LIST}

_MAX_AGENT_TURNS = 12

_SYSTEM = """You are a helpful assistant for managing the user's email inbox.
Available tools (call them by these exact names only):
- get_unread_emails — use when the user wants recent, latest, or unread messages.
- send_mail — use when they ask you to send email (needs subject and content/body).

After a tool returns data, answer in a short, plain summary using only information from that output.
Do not invent senders, subjects, or dates. Do not repeat the same sentence or phrase."""

_NO_TOOLS_TAIL = (
    "\n\nTool calling is not available in this deployment. If Context is provided below, "
    "summarize it only from that text. Otherwise explain briefly what the user could ask "
    "(e.g. show latest emails) or that sending mail needs a model/API that supports tools."
)


def _should_bind_tools() -> bool:
    flag = os.environ.get("OPENAI_BIND_TOOLS", "").strip().lower()
    if flag in ("0", "false", "no"):
        return False
    if flag in ("1", "true", "yes"):
        return True
    base = (
        os.environ.get("OPENAI_BASE_URL") or os.environ.get("OPEN_BASE_URL") or ""
    ).lower()
    if "model-runner" in base or "/engines/v1" in base:
        return False
    return True


def _read_inbox_intent(q: str) -> bool:
    q = q.lower()
    if not any(h in q for h in ("email", "mail", "inbox", "unread")):
        return False
    return any(
        v in q
        for v in (
            "show",
            "list",
            "get",
            "read",
            "check",
            "latest",
            "recent",
            "last",
            "what",
            "see",
        )
    )


def _run_email_agent_no_tools(query: str) -> str:
    llm = get_openai_llm()
    if _read_inbox_intent(query):
        ctx = get_unread_emails.invoke(
            {"unread_only": False, "hours_ago": 168, "limit": 30}
        )
        messages = [
            SystemMessage(content=_SYSTEM + _NO_TOOLS_TAIL),
            HumanMessage(content=query),
            HumanMessage(content=f"Context:\n{ctx}"),
        ]
    else:
        messages = [
            SystemMessage(content=_SYSTEM + _NO_TOOLS_TAIL),
            HumanMessage(content=query),
        ]
    ai_msg = llm.invoke(messages)
    if isinstance(ai_msg, str):
        return ai_msg.strip()
    return (getattr(ai_msg, "content", None) or "").strip()


def _run_email_agent(query: str) -> str:
    if not _should_bind_tools():
        return _run_email_agent_no_tools(query)
    llm = get_openai_llm().bind_tools(_EMAIL_TOOL_LIST)
    messages = [
        SystemMessage(content=_SYSTEM),
        HumanMessage(content=query),
    ]
    for _ in range(_MAX_AGENT_TURNS):
        ai_msg = llm.invoke(messages)
        # Some stacks (e.g. certain OpenAI-compatible APIs) return a bare str from invoke.
        if isinstance(ai_msg, str):
            return ai_msg.strip()
        tool_calls = getattr(ai_msg, "tool_calls", None) or []
        if not tool_calls:
            return (getattr(ai_msg, "content", None) or "").strip()
        messages.append(ai_msg)
        for tc in tool_calls:
            name = tc["name"]
            args = tc.get("args") or {}
            tool = _TOOL_BY_NAME.get(name)
            if tool is None:
                out = f"Unknown tool: {name}"
            else:
                out = tool.invoke(args)
            messages.append(
                ToolMessage(content=str(out), tool_call_id=tc["id"])
            )
    return (
        "The assistant stopped after too many steps. "
        "Try a more capable model or check IMAP/SMTP configuration."
    )


def email_assistant(query: str) -> str:
    return _run_email_agent(query)


def generate_email_message(query: str) -> str:
    return _run_email_agent(query)