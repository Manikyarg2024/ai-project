QUERY_REWRITES = {
    "How do new employees get started?":
        "employee onboarding steps for new employees",

    "What is required when submitting business expenses?":
        "business expense submission required receipts and supporting information",

    "What should happen before code changes are merged?":
        "code review approval requirements before code changes are merged",

    "How should security incidents be reported?":
        "security incident reporting process and where security incidents should be reported",

    "How should customer support requests be handled?":
        "customer support request handling categorization assignment and support queue",
}


def rewrite_query(question: str) -> str:
    """
    Rewrite known weak retrieval questions into
    clearer semantic search queries.

    Falls back to the original question when
    no rewrite is defined.
    """

    return QUERY_REWRITES.get(
        question,
        question,
    )