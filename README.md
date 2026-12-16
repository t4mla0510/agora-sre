<a id="readme-top"></a>

<p align="center">
  <img src="assets/logo.png" alt="Agora" width="320">
</p>

<h1 align="center">Agora</h1>

<p align="center">
  Turn project documents into a software requirements specification through simulated stakeholder meetings.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-10B981" alt="Apache 2.0"></a>
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white" alt="Python 3.11">
  <img src="https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white" alt="Next.js 16">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white" alt="Docker Compose">
</p>

<p align="center">
  <a href="#getting-started"><strong>Get started</strong></a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="https://github.com/t4mla0510/agora-sre/issues">Report an issue</a>
</p>

<details>
  <summary>Table of Contents</summary>
  <ol>
    <li><a href="#about-the-project">About the Project</a></li>
    <li><a href="#how-it-works">How It Works</a></li>
    <li><a href="#architecture">Architecture</a></li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#1-clone-the-repository">Clone the repository</a></li>
        <li><a href="#2-configure-environment-variables">Configure environment variables</a></li>
        <li><a href="#3-run-agora">Run Agora</a></li>
        <li><a href="#4-access">Access</a></li>
      </ul>
    </li>
    <li><a href="#optional-settings">Optional Settings</a></li>
    <li><a href="#license">License</a></li>
  </ol>
</details>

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

### Prerequisites

- Git and Docker Compose 2.23.1 or newer
- A Zep Cloud API key
- An OpenAI-compatible provider that supports chat and embeddings

| Setup | Runs in Docker | Additional tools |
| --- | --- | --- |
| [Docker (recommended)](#docker-recommended) | All five services | None |
| [Local development](#local-development) | MongoDB, PlantUML and draw.io | Python 3.11, [uv](https://docs.astral.sh/uv/), Node.js 20.12+ and npm |

### 1. Clone the repository

```bash
git clone https://github.com/t4mla0510/agora-sre.git
cd agora-sre
cp .env.example .env
```

In PowerShell, use `Copy-Item .env.example .env` for the last command.

### 2. Configure environment variables

Edit the root `.env` file. For the OpenAI example below, replace the two API keys and choose a URL-safe MongoDB password. Keep the other defaults from [`.env.example`](.env.example).

```dotenv
LLM_API_KEY=your-openai-api-key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL_NAME=gpt-6-luna
LLM_EMBEDDING_MODEL=text-embedding-3-small
ZEP_API_KEY=your-zep-api-key
MONGO_ROOT_PASSWORD=your-mongodb-password
```

For another provider, use its API key, base URL and model IDs. Docker and local development share these settings. To use the bundled LiteLLM gateway, see [Optional Settings](#optional-settings).

### 3. Run Agora

Choose one setup and run its commands from the repository root.

#### Docker (recommended)

```bash
docker compose up -d --build
```

Continue to [Access](#4-access).

#### Local Development

Run Next.js and Flask on your machine. Uncomment `MONGODB_URI` in `.env` and replace the placeholders with your MongoDB username, password and database name.

```dotenv
MONGODB_URI=mongodb://<username>:<password>@localhost:27017/<db_name>?authSource=admin
```

Install dependencies once.

```bash
npm run setup:all
uv run --directory backend playwright install chromium
```

Start the supporting services and the development servers.

```bash
docker compose up -d mongodb plantuml drawio
npm run dev
```

### 4. Access

- [Agora](http://localhost:3000)
- [API documentation](http://localhost:5000/apidocs/) (local development only)

## Optional Settings

<details>
<summary>LiteLLM Gateway</summary>

The `litellm` profile starts LiteLLM, PostgreSQL and Redis. Keep the Zep Cloud and MongoDB settings from step 2.

1. Uncomment the LiteLLM and PostgreSQL settings in `.env`. Choose a master key starting with `sk-`, a separate random salt and a URL-safe database password. Keep the salt stable.
2. Update the local URL and the Docker override.

   ```dotenv
   LLM_BASE_URL=http://localhost:8092/v1
   COMPOSE_LLM_BASE_URL=http://litellm:4000/v1
   ```

3. Start the gateway.

   ```bash
   docker compose --profile litellm up -d litellm
   ```

4. Sign in to the [LiteLLM dashboard](http://127.0.0.1:8092/ui) with `LITELLM_DB_USER` and `LITELLM_DB_PASSWORD`. Register both models using your provider credentials. Match their aliases to `LLM_MODEL_NAME` and `LLM_EMBEDDING_MODEL`.
5. Create a virtual key for both models and save it as `LLM_API_KEY` in `.env`.

**Docker** — Run `docker compose --profile litellm up -d --build`. To enable the gateway by default on your machine, add `COMPOSE_PROFILES=litellm` to your local `.env`. You can then use `docker compose up -d`.

**Local development** — Follow the [local setup](#local-development) and add `litellm` to the supporting services command.

```bash
docker compose --profile litellm up -d mongodb plantuml drawio litellm
npm run dev
```

**Switch back to a direct provider** — Run `docker compose --profile litellm --profile embedding down`. Remove `COMPOSE_PROFILES` and `COMPOSE_LLM_BASE_URL` from `.env`, then restore the provider settings from [step 2](#2-configure-environment-variables).

</details>

<details>
<summary>GPU Embeddings</summary>

Complete the LiteLLM setup first. On a machine with a compatible NVIDIA GPU, uncomment `TEI_MODEL_ID` in `.env` and choose an embedding model.

```bash
docker compose --profile litellm --profile embedding up -d
```

For local development, append `mongodb plantuml drawio litellm tei` to the command. Configure LiteLLM to use `http://tei:80` for Text Embeddings Inference (TEI).

To enable both profiles by default, set `COMPOSE_PROFILES=litellm,embedding` in your local `.env`.

</details>

## License

Agora is distributed under the [Apache License 2.0](LICENSE).

<p align="right"><a href="#readme-top">Back to top</a></p>
