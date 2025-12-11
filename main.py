import os
from dotenv import load_dotenv # pyright: ignore[reportMissingImports]
from google import genai
import argparse
from google.genai import types # pyright: ignore[reportMissingImports]

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key == None:
    raise RuntimeError("GEMINI_API_KEY NOT FOUND!")
client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

response = client.models.generate_content(
    model = 'gemini-2.5-flash-lite', # Using different model, it's more reliable.
    contents = messages
)
if response.usage_metadata == None:
    raise RuntimeError("Couldn't get usage_metadata (failed request?)")

if args.verbose:
    print(  f"User prompt: {args.user_prompt}",
            f"Prompt tokens: {response.usage_metadata.prompt_token_count}",
            f"Response tokens: {response.usage_metadata.candidates_token_count}",
            sep="\n"
    )
print(response.text)