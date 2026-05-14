# RAG PDF — LangChain + Postgres/pgVector

Ingestão de um PDF em banco vetorial (pgvector) e chat CLI que responde **apenas** com base no conteúdo do PDF. Implementação do exercício *Ingestão e Busca Semântica com LangChain e Postgres* (Full Cycle).

- **LLM/Embeddings:** Gemini (`gemini-2.5-flash-lite` + `models/gemini-embedding-001`). Trocável para OpenAI com pequena edição em `src/ingest.py` e `src/search.py`.
- **Banco vetorial:** PostgreSQL + extensão `pgvector`.
- **Splitter:** `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)`.
- **Busca:** `similarity_search_with_score(query, k=10)`.

## Estrutura

```
.
├── docker-compose.yml      # Postgres + pgvector (opcional)
├── requirements.txt
├── .env.example
├── document.pdf            # PDF que será ingerido
├── src/
│   ├── ingest.py           # lê PDF, faz chunks, gera embeddings, grava no Postgres
│   ├── search.py           # busca semântica + chamada ao LLM
│   └── chat.py             # CLI interativo
├── make_sample_pdf.py      # gera PDF sintético de demonstração
└── README.md
```

## Pré-requisitos

- Python 3.10+
- PostgreSQL com extensão `pgvector` — via **Docker** (recomendado) ou nativo
- Chave de API do Gemini ([aistudio.google.com/apikey](https://aistudio.google.com/apikey))

## Configuração

```bash
git clone <URL_DO_SEU_FORK>.git
cd <pasta>

# Ambiente virtual
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# .env
cp .env.example .env
# edite .env e preencha GOOGLE_API_KEY
```

Conteúdo padrão do `.env`:

```env
GOOGLE_API_KEY=AIza...
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/rag
PG_COLLECTION_NAME=documents_gemini
PDF_PATH=document.pdf
EMBEDDING_MODEL=models/gemini-embedding-001
LLM_MODEL=gemini-2.5-flash-lite
```

## Subir o banco

### Opção A — Docker (recomendado)

```bash
docker compose up -d
docker exec -it pgvector_db psql -U postgres -d rag -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### Opção B — PostgreSQL nativo (Ubuntu 22.04)

```bash
# Repositório PGDG (traz o pacote pgvector)
sudo install -d /usr/share/postgresql-common/pgdg
sudo curl -fsSL -o /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc \
  https://www.postgresql.org/media/keys/ACCC4CF8.asc
echo "deb [signed-by=/usr/share/postgresql-common/pgdg/apt.postgresql.org.asc] https://apt.postgresql.org/pub/repos/apt jammy-pgdg main" \
  | sudo tee /etc/apt/sources.list.d/pgdg.list
sudo apt-get update
sudo apt-get install -y postgresql-14 postgresql-14-pgvector

# Banco + usuário + extensão
sudo -u postgres psql -c "ALTER USER postgres WITH PASSWORD 'postgres';"
sudo -u postgres psql -c "CREATE DATABASE rag;"
sudo -u postgres psql -d rag -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

## Executar

```bash
# 1) Ingestão (lê document.pdf, gera chunks/embeddings e grava no Postgres)
python src/ingest.py

# 2) Chat interativo
python src/chat.py
```

Pergunta única (sem REPL):

```bash
python src/search.py "Qual o faturamento da Empresa SuperTechIABrazil?"
```

## Exemplos de uso

```
PERGUNTA: Qual o faturamento da Empresa SuperTechIABrazil?
RESPOSTA: R$ 10.000.000,00

PERGUNTA: Qual o faturamento da Alfa Energia S.A.?
RESPOSTA: R$ 722.875.391,46

PERGUNTA: Quantos clientes temos em 2024?
RESPOSTA: Não tenho informações necessárias para responder sua pergunta.

PERGUNTA: Qual a capital da França?
RESPOSTA: Não tenho informações necessárias para responder sua pergunta.
```

## Trocar o PDF

```bash
cp /caminho/novo.pdf document.pdf

# Limpar embeddings antigos para não misturar com o PDF anterior
psql "postgresql://postgres:postgres@localhost:5432/rag" -c \
  "DELETE FROM langchain_pg_embedding WHERE collection_id IN \
   (SELECT uuid FROM langchain_pg_collection WHERE name='documents_gemini');"

python src/ingest.py
python src/chat.py
```

## Trocar para OpenAI

1. No `.env`:
   ```env
   OPENAI_API_KEY=sk-...
   EMBEDDING_MODEL=text-embedding-3-small
   LLM_MODEL=gpt-5-nano
   PG_COLLECTION_NAME=documents_openai
   ```
2. Em `src/ingest.py` e `src/search.py`, trocar:
   - `from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI`
   - para `from langchain_openai import OpenAIEmbeddings, ChatOpenAI`
   - e ajustar as classes correspondentes.

## Problemas comuns

- **`RESOURCE_EXHAUSTED 429`** no ingest: free tier do Gemini estourou. Aguarde 1 minuto — o script já tem retry com backoff.
- **`insufficient_quota`** OpenAI: conta sem créditos.
- **PDF não encontrado:** confirme que `document.pdf` está na raiz do projeto.
- **Conexão Postgres recusada:** `sudo systemctl restart postgresql` (ou `docker compose up -d`).
