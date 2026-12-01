
from pydantic import BaseModel, Field, ConfigDict

from agents.tool_registry import Tool
from rag.knowledge_base import KnowledgeBase


class KnowledgeSearchInput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    query: str = Field(
        min_length=1,
        max_length=500
    )


class KnowledgeIndexInput(BaseModel):

    model_config = ConfigDict(extra="forbid")


def register_rag_tools(registry):

    knowledge_base = KnowledgeBase()

    def search_knowledge(query: str):

        try:

            result = knowledge_base.search(
                query=query,
                top_k=3
            )

            print(
                f"[RAG] Retrieved "
                f"{len(result['results'])} chunks."
            )

            return result

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def refresh_knowledge():

        try:

            result = (
                knowledge_base.index_documents()
            )

            print("[RAG] Knowledge index refreshed.")

            return result

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    registry.register(
        Tool(
            name="search_knowledge",
            description=(
                "Search indexed workspace documents "
                "for information relevant to a question. "
                "Use for questions about the user's "
                "documents, knowledge base or project."
            ),
            parameters=KnowledgeSearchInput,
            function=search_knowledge
        )
    )

    registry.register(
        Tool(
            name="refresh_knowledge",
            description=(
                "Rebuild the local knowledge index "
                "from workspace documents. Use only "
                "when the user explicitly requests "
                "refreshing or indexing documents."
            ),
            parameters=KnowledgeIndexInput,
            function=refresh_knowledge
        )
    )

    print("[RAG] Registered 2 knowledge tools.")

    return registry
