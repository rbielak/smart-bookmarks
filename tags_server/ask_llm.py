#!/usr/bin/env python3
import os
import sys
import argparse
from openai import OpenAI

"""
 This is a test program for calling LLMs with the OpenAI API.
 It allows to specify a system prompt, in particular to disable "thinking"
"""

def main():
    parser = argparse.ArgumentParser(
        description="Make a call to an LLM model using the OpenAI API."
    )
    parser.add_argument(
        "-s",
        "--system",
        type=str,
        default="You are a helpful assistant.",
        help="The system prompt to set the behavior of the assistant."
    )
    parser.add_argument(
        "-p",
        "--prompt",
        type=str,
        required=True,
        help="The user prompt / message for the assistant."
    )
    parser.add_argument(
        "-m",
        "--model",
        type=str,
        default=os.getenv("OPENAI_MODEL", "local-model"),
        help="The model to use (default: local-model, or OPENAI_MODEL env var)."
    )

    args = parser.parse_args()

    # Retrieve API key from environment variable
    api_key = os.getenv("OPENAI_API_KEY", "not_needed")
    base_url = os.getenv("OPENAI_BASE_URL", "http://localhost:1234/v1")  # Support custom endpoints (e.g., LM Studio, Ollama)

    print(f"Using model: {args.model} with url: {base_url}")
    print(f"System prompt: {args.system}")
    print("-----------------")
    # Note: If base_url is specified, some local servers don't require a real API key.
    if not api_key and not base_url:
        print("Error: OPENAI_API_KEY environment variable is not set.", file=sys.stderr)
        print("Please set it using: export OPENAI_API_KEY='your_api_key_here'", file=sys.stderr)
        sys.exit(1)

    try:
        # Initialize client (uses standard env vars or custom parameters)
        client = OpenAI(
            api_key="not-needed",
            base_url=base_url
        )

        messages = [
            {"role": "system", "content": args.system},
            {"role": "user", "content": args.prompt}
        ]

        # Call the OpenAI chat completions API
        response = client.chat.completions.create(
            model=args.model,
            messages=messages
        )

        # Print the output response from the model
        print(response.choices[0].message.content)

    except Exception as e:
        print(f"Error calling OpenAI API: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
