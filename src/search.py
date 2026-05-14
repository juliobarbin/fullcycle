import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_postgres import PGVector
from langchain_core.prompts import PromptTemplate

load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]
COLLECTION = os.getenv("PG_COLLECTION_NAME", "documents_gemini")
EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "models/embedding-001")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash-lite")

PROMPT_TEMPLATE = """CONTEXTO:
{contexto}

REGRAS:
- Responda somente com base no CONTEXTO.
- Se a informação não estiver explicitamente no CONTEXTO, responda:
  "Não tenho informações necessárias para responder sua pergunta."
- Nunca invente ou use conhecimento externo.
- Nunca produza opiniões ou interpretações além do que está escrito.

EXEMPLOS DE PERGUNTAS FORA DO CONTEXTO:
Pergunta: "Qual é a capital da França?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Quantos clientes temos em 2024?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Você acha isso bom ou ruim?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

PERGUNTA DO USUÁRIO:
{pergunta}

RESPONDA A "PERGUNTA DO USUÁRIO"."""


def _store():
    return PGVector(
        embeddings=GoogleGenerativeAIEmbeddings(model=EMBED_MODEL),
        collection_name=COLLECTION,
        connection=DATABASE_URL,
        use_jsonb=True,
    )


def search_prompt(question: str) -> str:
    store = _store()
    results = store.similarity_search_with_score(question, k=10)
    contexto = "\n\n".join(doc.page_content.strip() for doc, _ in results)
    return PromptTemplate.from_template(PROMPT_TEMPLATE).format(
        contexto=contexto, pergunta=question
    )


def answer(question: str) -> str:
    prompt = search_prompt(question)
    llm = ChatGoogleGenerativeAI(model=LLM_MODEL, temperature=0)
    return llm.invoke(prompt).content.strip()


if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "Qual o faturamento da Empresa SuperTechIABrazil?"
    print(answer(q))
