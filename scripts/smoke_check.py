from app import config
from app import database
from app import rag
from app import safety
from app import voice


def main() -> None:
    print("Configuration module: OK")
    print("Database module: OK")
    print("RAG module: OK")
    print("Safety module: OK")
    print("Voice module: OK")
    print("Smoke check passed.")


if __name__ == "__main__":
    main()