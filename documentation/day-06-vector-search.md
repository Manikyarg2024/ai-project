# Day 06 - Vector Indexing and Semantic Search

## Objective

Build the vector indexing and semantic search layer for the document
chunks generated during Day 05.

The pipeline converts document chunks into embeddings, stores them in
a FAISS vector index, and retrieves the most relevant chunks for a
natural-language question.

---

## 1. Input Dataset

Day 05 generated:

- Documents: 30
- Chunks: 57
- Input file: `data/chunks.jsonl`

Each chunk contains metadata such as:

- `chunk_id`
- `document_id`
- `title`
- `source_path`
- `updated_at`
- `chunk_index`
- `category`
- `team`
- `content`

---

## 2. Embedding Generation

Embedding model:

`sentence-transformers/all-MiniLM-L6-v2`

Embedding dimension:

`384`

The embeddings are generated in batches.

The implementation also reuses existing embeddings when the source
chunk has not changed, avoiding unnecessary regeneration.

### Command

```bash
python scripts/generate_embeddings.py


### Command

```bash
python scripts/generate_embeddings.py
