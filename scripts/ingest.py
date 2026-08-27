import argparse

from app.ingest import ingest_folder


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ingest approved documents into the RAG pipeline."
    )

    parser.add_argument(
        "input_folder",
        help="Folder containing approved TXT/Markdown documents.",
    )

    parser.add_argument(
        "--chunk-size",
        type=int,
        default=500,
        help="Target chunk size in characters.",
    )

    parser.add_argument(
        "--overlap",
        type=int,
        default=50,
        help="Chunk overlap in characters.",
    )

    args = parser.parse_args()

    print("=== DAY 07 RAG INGESTION ===")
    print(f"Input folder : {args.input_folder}")
    print(f"Chunk size   : {args.chunk_size}")
    print(f"Overlap      : {args.overlap}")
    print()

    result = ingest_folder(
        folder_path=args.input_folder,
        chunk_size=args.chunk_size,
        overlap=args.overlap,
    )

    print()
    print("=== INGESTION SUMMARY ===")
    print(f"Documents found     : {result['documents_found']}")
    print(f"Documents processed : {result['documents_processed']}")
    print(f"Documents failed    : {result['documents_failed']}")
    print(f"Chunks created      : {result['chunks_created']}")


if __name__ == "__main__":
    main()