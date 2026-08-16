ai-project/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── document_loader.py
│   ├── model_client.py
│   ├── rag.py
│   ├── safety.py
│   └── voice.py
│
├── data/
│   └── documents.db
│
├── documentation/
│   └── .gitkeep
│
├── evals/
│   └── .gitkeep
│
├── outputs/
│   │
│   ├── summarization/
│   │   ├── normal_v1.txt
│   │   └── ambiguous_v2.txt
│   │
│   ├── extraction/
│   │   └── normal_v1.txt
│   │
│   └── classification/
│       └── normal_v1.txt
│
├── prompts/
│   ├── summarization_v1.txt
│   ├── summarization_v2.txt
│   ├── extraction_v1.txt
│   └── classification_v1.txt
│
├── samples/
│   │
│   ├── summarization/
│   │   ├── normal.txt
│   │   ├── long.txt
│   │   ├── ambiguous.txt
│   │   └── incomplete.txt
│   │
│   ├── extraction/
│   │   ├── normal.txt
│   │   ├── long.txt
│   │   ├── ambiguous.txt
│   │   └── incomplete.txt
│   │
│   ├── classification/
│   │   ├── normal.txt
│   │   ├── long.txt
│   │   ├── ambiguous.txt
│   │   └── incomplete.txt
│   │
│   ├── valid_document.json
│   └── invalid_document.json
│
├── scripts/
│   ├── prompt_playground.py
│   ├── smoke_check.py
│   └── test_model_client.py
│
├── tests/
│   ├── __init__.py
│   └── test_document_loader.py
│
├── .env
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
└── schema.sql


Day 01
Project Foundation
       ↓
Day 02
Document Loading + Validation + Event Logging
       ↓
Day 03
LLM Integration + Prompt Playground
       ↓
Future
RAG + Embeddings + Retrieval + AI Chat/Copilot