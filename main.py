# SOMEHOW FIXES the call_function not recognizing adjacent modules :)
import sys
sys.path.append('./functions')
#---
import os
from dotenv import load_dotenv # pyright: ignore[reportMissingImports]
from google import genai
import argparse
from google.genai import types # pyright: ignore[reportMissingImports]
from prompts import system_prompt
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from functions.call_function import call_function

available_functions = types.Tool(
    function_declarations=[schema_get_files_info, 
                           schema_get_file_content,
                           schema_run_python_file,
                           schema_write_file],
)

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

for _ in range(20):
    response = client.models.generate_content(
        model = 'gemini-2.5-flash', # Using different model, it's more reliable.
        contents = messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        )
    )
    if response.usage_metadata == None:
        raise RuntimeError("Couldn't get usage_metadata (failed request?)")

    if args.verbose:
        print(  f"User prompt: {args.user_prompt}",
                f"Prompt tokens: {response.usage_metadata.prompt_token_count}",
                f"Response tokens: {response.usage_metadata.candidates_token_count}",
                sep="\n"
        )


    call_responses = []
    if response.function_calls == None or len(response.function_calls) == 0:
        print(response.text)
        break
    else:
        # supposed to iterated over candidates for some reason (probly a good one xd)?
        for candit in response.candidates:
            messages.append(candit.content)
        for function_call_part in response.function_calls:
            call_response = call_function(function_call_part)
            if not call_response.parts[0].function_response.response:
                raise Exception("Error: AI Function call didn't return expected data")
            call_responses.append(call_response.parts[0])

            messages.append(
                types.Content(role="user", parts=[types.Part(text=call_response.parts[0].function_response.response["result"])])
            )

            if args.verbose:
                print(f"-> {call_response.parts[0].function_response.response}")
    
    