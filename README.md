# AI Project

Initial project foundation for the AI/RAG application.

## Project Structure

```text
ai-project/
├── app/
│   ├── config.py
│   ├── database.py
│   ├── rag.py
│   ├── safety.py
│   └── voice.py
├── tests/
├── scripts/
│   └── smoke_check.py
├── evals/
├── documentation/
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Requirements

- Python 3.12
- Git

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/manikyarg/ai-project.git
cd ai-project
```

### 2. Create a virtual environment

```bash
python3.12 -m venv .venv
```

### 3. Activate the virtual environment

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -e ".[dev]"
```

### 5. Configure the environment

Copy the example environment file:

```bash
cp .env.example .env
```

Add your local configuration values to `.env` when required.

Do not commit `.env` or real API keys.

### 6. Run the smoke check

```bash
python scripts/smoke_check.py
```

Expected output:

```text
Configuration module: OK
Database module: OK
RAG module: OK
Safety module: OK
Voice module: OK
Smoke check passed.
```

## Development

The application skeleton currently contains modules for:

- Configuration
- Database access
- RAG
- Safety
- Voice

Feature implementation will be added in later development tasks.