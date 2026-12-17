<a id="readme-top"></a>

<p align="center">
  <img src="assets/logo.png" alt="Agora" width="320">
</p>

<h1 align="center">Agora</h1>

<p align="center">
  Turn project documents into a software requirements specification through simulated stakeholder meetings.
</p>

<p align="center">
  <a href="https://github.com/t4mla0510/agora-sre/releases/latest"><img src="https://img.shields.io/github/v/release/t4mla0510/agora-sre?label=Release" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-10B981" alt="Apache 2.0"></a>
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white" alt="Python 3.11">
  <img src="https://img.shields.io/badge/Flask-3.1.3-000000?logo=flask&logoColor=white" alt="Flask 3.1.3">
  <img src="https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white" alt="Next.js 16">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white" alt="Docker Compose">
</p>

## Table of Contents

1. [About the Project](#about-the-project)
2. [How It Works](#how-it-works)
3. [Architecture](#architecture)
4. [Getting Started](#getting-started)
5. [Optional Settings](#optional-settings)
6. [License](#license)

## About the Project

Suppose a draft says that users must cancel a booking at least 24 hours in advance. Did the project brief specify that deadline, or did a simulated stakeholder propose it?

Agora helps analysts trace decisions like this from the project documents through a simulated meeting to the Software Requirements Specification (SRS). Reviewers can inspect the transcript, question the AI agents who played stakeholder roles and flag assumptions for the project team to resolve before approval.

## How It Works

1. **Build the knowledge graph.** Upload PDF, DOCX, Markdown or plain text files and describe the decisions the meeting should address. Agora uses Zep Cloud to map the entities and relationships in your documents.
2. **Prepare the meeting.** Review the stakeholder profiles and agenda that Agora generates from the project brief.
3. **Run the simulation.** AI agents discuss the brief in an OASIS meeting. Agora extracts requirements from the transcript for review.
4. **Draft the SRS.** Choose an IEEE, NASA or Agile template. Edit the chapters, add UML or entity–relationship diagrams and export the report as Markdown, DOCX, PDF or ZIP. You can also export diagrams for draw.io.
5. **Review and sign off.** Check the evidence for each requirement, resolve open questions with your team and approve a baseline. Later edits create a new version for review.

## Architecture

<p align="center">
  <img src="assets/architecture.png" alt="Agora architecture from document ingestion through multi-agent simulation to SRS generation" width="900">
</p>

## Getting Started

Both setups require Git and Docker Compose 2.23.1 or newer.

| Setup | How it runs | Additional tools |
| --- | --- | --- |
| **[Docker](#docker) (recommended)** | Docker runs the entire application. | None |
| [Local Development](#local-development) | Run Next.js and Flask locally. Docker runs MongoDB, PlantUML and draw.io. | Python 3.11, [uv](https://docs.astral.sh/uv/), Node.js 20.12+ and npm |

### 1. Clone the repository

```bash
git clone https://github.com/t4mla0510/agora-sre.git
cd agora-sre
cp .env.example .env
```

### 2. Configure environment variables

In `.env`, enter your API keys and choose a URL-safe MongoDB password.

```dotenv
LLM_API_KEY=your-provider-api-key
ZEP_API_KEY=your-zep-cloud-api-key
MONGO_ROOT_PASSWORD=your-mongodb-password
```

To switch providers, update `LLM_BASE_URL`, `LLM_MODEL_NAME` and `LLM_EMBEDDING_MODEL`. To use LiteLLM, see [LiteLLM Gateway](#litellm-gateway).

### 3. Run Agora

Choose **one** setup below, then open [Agora](http://localhost:3000).

#### Docker

```bash
docker compose up -d --build
```

#### Local Development

Uncomment `MONGODB_URI` in `.env`. With the default username and database, replace `<password>` with the password from step 2.

```dotenv
MONGODB_URI=mongodb://admin:<password>@localhost:27017/agora?authSource=admin
```

```bash
# First run only
npm run setup:all
uv run --directory backend playwright install chromium

# Start the app
docker compose up -d mongodb plantuml drawio
npm run dev
```

[API documentation](http://localhost:5000/apidocs/) is available during local development.

## Optional Settings

Skip this section if Agora connects directly to your model provider.

<a id="litellm-gateway"></a>
<details>
<summary><strong>LiteLLM Gateway</strong> — Manage models and API keys in one dashboard</summary>

#### First-time setup

**1. Configure the gateway.** In `.env`, uncomment the LiteLLM and PostgreSQL settings. Keep your MongoDB and Zep Cloud settings unchanged.

| Variable | What to set |
| --- | --- |
| `LITELLM_MASTER_KEY` | A random secret starting with `sk-` |
| `LITELLM_SALT_KEY` | A separate random secret. Keep it unchanged after setup. |
| `LITELLM_DB_USER`, `LITELLM_DB_PASSWORD` | A username and URL-safe password for PostgreSQL and the dashboard |

Set both URLs so Agora can reach LiteLLM from your machine or from Docker.

```dotenv
LLM_BASE_URL=http://localhost:8092/v1
COMPOSE_LLM_BASE_URL=http://litellm:4000/v1
```

**2. Start LiteLLM.** Compose also starts PostgreSQL and Redis.

```bash
docker compose --profile litellm up -d litellm
```

**3. Connect your models.**

- Sign in to the [LiteLLM dashboard](http://127.0.0.1:8092/ui) with `LITELLM_DB_USER` and `LITELLM_DB_PASSWORD`.
- Add your chat and embedding models using your provider credentials. Set `LLM_MODEL_NAME` and `LLM_EMBEDDING_MODEL` in `.env` to their LiteLLM aliases.
- Create a virtual key with access to both models. Paste it into `LLM_API_KEY` in `.env`.

#### Run Agora with LiteLLM

**Docker**

```bash
docker compose --profile litellm up -d --build
```

**Local development** — Complete the [local setup](#local-development) first, then use these commands instead of the standard startup commands.

```bash
docker compose --profile litellm up -d mongodb plantuml drawio litellm
npm run dev
```

To enable LiteLLM by default, add `COMPOSE_PROFILES=litellm` to your local `.env`. You can then omit `--profile litellm` from either command.

#### Switch back to a direct provider

Stop the stack with `docker compose --profile litellm --profile embedding down`. Remove `COMPOSE_PROFILES` and `COMPOSE_LLM_BASE_URL` from `.env`, then restore your [provider URL, API key and model IDs](#2-configure-environment-variables).

</details>

<details>
<summary><strong>GPU Embeddings</strong> — Run the embedding model on your NVIDIA GPU</summary>

This option runs Text Embeddings Inference (TEI) locally. Your chat model stays unchanged. You need Docker with NVIDIA GPU support and a working [LiteLLM gateway](#litellm-gateway).

1. Uncomment `TEI_MODEL_ID` in `.env` and choose an embedding model, such as `BAAI/bge-m3`.
2. Start TEI alongside your running gateway.

   ```bash
   docker compose --profile embedding up -d tei
   ```

3. In the [LiteLLM dashboard](http://127.0.0.1:8092/ui), point the embedding model at `http://tei:80`. Its alias must match `LLM_EMBEDDING_MODEL`.

#### Start both services together

**Docker**

```bash
docker compose --profile litellm --profile embedding up -d
```

**Local development**

```bash
docker compose --profile litellm --profile embedding up -d mongodb plantuml drawio litellm tei
npm run dev
```

To enable both profiles by default, set `COMPOSE_PROFILES=litellm,embedding` in your local `.env`.

</details>

## License

Agora is distributed under the [Apache License 2.0](LICENSE).

<p align="right"><a href="#readme-top">Back to top</a></p>
