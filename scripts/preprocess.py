import argparse
import json
from pathlib import Path

from app.chunker import chunk_text
from app.preprocessing import load_documents


def create_chunks(
    documents,
    chunk_size: int,
    overlap: int,
) -> list[dict]:
    """
    Convert preprocessed documents into traceable chunks.
    """

    all_chunks = []

    for document in documents:

        chunks = chunk_text(
            document.content,
            chunk_size=chunk_size,
            overlap=overlap,
        )

        for index, content in enumerate(chunks):

            chunk = {
                "chunk_id": (
                    f"{document.document_id}_chunk_{index:03d}"
                ),
                "document_id": document.document_id,
                "title": document.title,
                "source_path": document.source_path,
                "updated_at": document.updated_at,
                "chunk_index": index,
                "category": document.category,
                "team": document.team,
                "content": content,
            }

            all_chunks.append(chunk)

    return all_chunks


def write_jsonl(
    chunks: list[dict],
    output_path: Path,
) -> None:
    """Write chunks to a JSONL file."""

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open(
        "w",
        encoding="utf-8",
    ) as file:

        for chunk in chunks:
            file.write(
                json.dumps(
                    chunk,
                    ensure_ascii=False,
                )
                + "\n"
            )


def main() -> int:

    parser = argparse.ArgumentParser(
        description=(
            "Preprocess approved documents into "
            "traceable chunks."
        )
    )

    parser.add_argument(
        "input_folder",
        help="Folder containing approved TXT/Markdown documents",
    )

    parser.add_argument(
        "--output",
        default="data/chunks.jsonl",
        help="Output JSONL path",
    )

    parser.add_argument(
        "--chunk-size",
        type=int,
        default=500,
        help="Target chunk size in characters",
    )

    parser.add_argument(
        "--overlap",
        type=int,
        default=50,
        help="Chunk overlap in characters",
    )

    args = parser.parse_args()

    print("=== DAY 05 PREPROCESSING ===")
    print(f"Input folder : {args.input_folder}")
    print(f"Output file  : {args.output}")
    print(f"Chunk size   : {args.chunk_size}")
    print(f"Overlap      : {args.overlap}")
    print()

    documents = load_documents(
        args.input_folder
    )

    print(f"Documents loaded: {len(documents)}")

    chunks = create_chunks(
        documents=documents,
        chunk_size=args.chunk_size,
        overlap=args.overlap,
    )

    print(f"Chunks created: {len(chunks)}")

    write_jsonl(
        chunks=chunks,
        output_path=Path(args.output),
    )

    print(f"Output written: {args.output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())