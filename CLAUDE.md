# CLAUDE.md

Este arquivo fornece orientações para o Claude Code (claude.ai/code) ao trabalhar com o código deste repositório.

## Projeto

CLI de RAG sobre um único PDF. Divide o PDF em chunks, gera embeddings com Gemini, armazena no PostgreSQL/pgvector e responde perguntas estritamente com base no contexto recuperado.

## Comandos

Todos assumem o diretório raiz do projeto e o uso da venv local.

```bash
# Setup (apenas na primeira vez)
python3 -m venv venv
./venv/bin/pip install -r requirements.txt

# Ingestão do PDF em ./document.pdf (chunk + embedding + gravação)
./venv/bin/python src/ingest.py

# Chat CLI interativo
./venv/bin/python src/chat.py

# Pergunta única (sem REPL)
./venv/bin/python src/search.py "Pergunta aqui?"

# Limpar vetores da coleção ativa antes de re-ingerir outro PDF
psql "postgresql://postgres:postgres@localhost:5432/rag" -c \
  "DELETE FROM langchain_pg_embedding WHERE collection_id IN \
   (SELECT uuid FROM langchain_pg_collection WHERE name='documents_gemini');"

# Regenerar PDF sintético de demonstração (SuperTechIABrazil)
./venv/bin/python make_sample_pdf.py
```

Não há testes, lint ou build.

## Arquitetura

Três scripts em `src/`, todos parametrizados por `.env`:

- `ingest.py` — `PyPDFLoader` → `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)` → `GoogleGenerativeAIEmbeddings` → `PGVector.add_documents`. A gravação é feita em lotes de 5 com `sleep` de 4s e retry com backoff para não estourar o rate limit do free tier do Gemini; sem esse batching o ingest retorna 429 em qualquer PDF de mais de poucas páginas.
- `search.py` — define o prompt canônico (que força a resposta "Não tenho informações necessárias…" quando o contexto recuperado não contém a informação), executa `similarity_search_with_score(query, k=10)`, concatena o `page_content` de todos os hits em `{contexto}` e chama `ChatGoogleGenerativeAI(temperature=0)`. `chat.py` é apenas um REPL sobre `search.answer`.
- As regras do prompt e o `k=10` da busca fazem parte da especificação da tarefa — alterá-los muda o comportamento esperado pelo exercício.

## Infraestrutura

O Postgres roda **nativo** (apt `postgresql-14` + `postgresql-14-pgvector` do repositório PGDG), não via Docker. O `docker-compose.yml` no repositório é o template original e não é usado nesta máquina. O `DATABASE_URL` no `.env` aponta para `localhost:5432`.

O nome da coleção (`PG_COLLECTION_NAME`, padrão `documents_gemini`) está atrelado à dimensão dos embeddings. Ao trocar de provedor/modelo de embeddings, use um novo nome de coleção — misturar dimensões na mesma coleção quebra a busca por similaridade.

## Troca de provedor (OpenAI ↔ Gemini)

A especificação aceita ambos. O código atualmente usa Gemini porque a chave OpenAI fornecida não tinha cota. Para voltar à OpenAI: troque `GoogleGenerativeAIEmbeddings`/`ChatGoogleGenerativeAI` por `OpenAIEmbeddings`/`ChatOpenAI` em `ingest.py` e `search.py`, defina `EMBEDDING_MODEL=text-embedding-3-small` e `LLM_MODEL=gpt-5-nano` (ou `gpt-4o-mini`) no `.env`, e use um novo `PG_COLLECTION_NAME`.

## Sobre o PDF

O `document.pdf` na raiz é o PDF oficial do curso (34 páginas, tabela com nome, faturamento e ano de fundação — incluindo a linha `SuperTechIABrazil → R$ 10.000.000,00` usada nos exemplos da especificação). O `make_sample_pdf.py` gera um substituto sintético menor quando o PDF original não está disponível.
