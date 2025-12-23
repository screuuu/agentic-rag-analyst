from dataclasses import dataclass

from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from app.services.vector_store import query_vector_store
from app.core.config import settings

# 1. Setup Resources 
search_tool = DuckDuckGoSearchRun()

llm = ChatOllama(
    model=settings.LLM_MODEL,
    base_url=settings.OLLAMA_BASE_URL,
    temperature=0
)

@dataclass
class AgentContext:
    context: str

async def generate_response(
    user_question: str,
    source_filter: str = None,
    web_search: bool = False
):
    # --------------------------------------------------
    # Always retrieve local documents
    # --------------------------------------------------
    relevant_docs = query_vector_store(
        user_question, k=5, filter_source=source_filter
    )

    context_text = "\n\n".join(
        [doc.page_content for doc in relevant_docs]
    ) if relevant_docs else ""

    # --------------------------------------------------
    # PATH A: LOCAL-ONLY RAG (UNCHANGED)
    # --------------------------------------------------
    if not web_search:
        prompt = ChatPromptTemplate.from_template("""
        You are a secure, local AI assistant.

        Answer the question STRICTLY using the context below.
        If the answer is not present, say:
        "I cannot find this information in your documents."

        Context:
        {context}

        Question:
        {question}
        """)

        chain = prompt | llm | StrOutputParser()

        response = chain.invoke({
            "context": context_text,
            "question": user_question
        })

        return {
            "answer": response,
            "sources": list({
                doc.metadata.get("source", "Unknown")
                for doc in relevant_docs
            })
        }

    # --------------------------------------------------
    # PATH B: WEB MODE (create_agent ✅)
    # --------------------------------------------------
    SYSTEM_PROMPT = """
    You are a research assistant.

    Strategy:
    1. First check the uploaded document context.
    2. If the answer is missing, use duckduckgo_search.
    3. If you use the web, explicitly say "searched the web".

    Uploaded Document Context:
    {context}
    """

    checkpointer = InMemorySaver()

    agent = create_agent(
        model=llm,
        system_prompt=SYSTEM_PROMPT,
        tools=[search_tool],
        context_schema=AgentContext,
        checkpointer=checkpointer
    )

    config = {
        "configurable": {
            "thread_id": "doc-chat-session"
        }
    }

    response = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": user_question}
            ]
        },
        config=config,
        context=AgentContext(context=context_text)
    )

    return {
        "answer": response["messages"][-1].content,
        "sources": list({
            doc.metadata.get("source", "Unknown")
            for doc in relevant_docs
        }) + ["Web Search"]
    }
