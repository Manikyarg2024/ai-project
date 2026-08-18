# Day 04 — Prompt Version Comparison

## Objective

Compare two versions of the summarization prompt using the same fixed 10-case test dataset.

The purpose was to measure whether structured output instructions improve response format reliability.

## Prompt Versions

### V1

The original summarization prompt requested plain bullet-point output:

- Key point 1
- Key point 2
- Key point 3

This format is human-readable but not directly machine-readable as JSON.

### V2

V2 retained the same summarization task and core rules but changed the output requirement to structured JSON:

```json
{
  "summary": [
    "Key point 1",
    "Key point 2",
    "Key point 3"
  ]
}