from app.model_client import ModelClient


def main() -> None:
    client = ModelClient()

    response = client.generate(
        "Explain in one sentence what an enterprise AI assistant does."
    )

    print("Model:", response.model)
    print("Latency:", f"{response.latency_ms:.2f} ms")
    print("Response:")
    print(response.text)


if __name__ == "__main__":
    main()