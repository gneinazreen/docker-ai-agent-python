from langgraph.prebuilt import create_react_agent
from langgraph.graph import END, START, MessagesState, StateGraph
from langchain_core.messages import AIMessage, HumanMessage

from api.ai.tools import send_mail, get_unread_emails, research_email
from api.ai.llms import get_openai_llm
from api.ai.assistants import _should_bind_tools, email_assistant

from langgraph_supervisor import create_supervisor

EMAIL_TOOLS_LIST = [send_mail, get_unread_emails, research_email]

_PROMPT = (
    "You are a helpful assistant for managing my email inbox for generating, "
    "sending, and reviewing emails."
)


def _compat_email_node(state: MessagesState):
    """Run inbox logic locally when the chat API cannot handle OpenAI-style tool calls."""
    content = ""
    for m in reversed(state["messages"]):
        if getattr(m, "type", None) == "human":
            c = m.content
            content = c if isinstance(c, str) else str(c)
            break
    text = email_assistant(content)
    return {"messages": [AIMessage(content=text)]}


def get_email_assistant():
    model = get_openai_llm()
    if not _should_bind_tools():
        builder = StateGraph(MessagesState)
        builder.add_node("agent", _compat_email_node)
        builder.add_edge(START, "agent")
        builder.add_edge("agent", END)
        return builder.compile(name="email_agent")
    return create_react_agent(
        model=model,
        tools=EMAIL_TOOLS_LIST,
        prompt=_PROMPT,
        name="email_agent",
    )

def get_research_assistant():
    model = get_openai_llm()
    if not _should_bind_tools():
        builder = StateGraph(MessagesState)
        builder.add_node("agent", _compat_email_node)
        builder.add_edge(START, "agent")
        builder.add_edge("agent", END)
        return builder.compile(name="research_agent")
    return create_react_agent(
        model=model,
        tools=[research_email],
        prompt=_PROMPT,
        name="research_agent",
    )
#supe = get_supervisor()
#supe.invoke({"messages": [{"role": "user", "content":"Find out how to create a latee then email me the result"}]})
_SUPERVISOR_PROMPT = (
    "You manage a research assistant and an email inbox manager assistant. "
    "Assign work to the appropriate specialist."
)


def get_supervisor():
    llm = get_openai_llm()
    email_agent = get_email_assistant()
    research_agent = get_research_assistant()
    return create_supervisor(
        agents=[email_agent, research_agent],
        model=llm,
        prompt=_SUPERVISOR_PROMPT,
    ).compile()


def invoke_email_agent(graph, user_text: str):
    """Invoke the email graph with a single user turn (correct `messages` shape)."""
    return graph.invoke({"messages": [HumanMessage(content=user_text)]})

