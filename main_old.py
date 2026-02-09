import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompts import system_prompt
from aiagent.functions.get_files_info import schema_get_files_info

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise RuntimeError("Environment variable GEMINI_API_KEY not set")

available_functions = types.Tool(function_declarations=[schema_get_files_info])

def main(prompt, verbose):
    # print("Hello from aiagent!")

    # prompt = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt, temperature=0
        ),
    )

    if response.usage_metadata is None:
        raise RuntimeError("No usage metadata - request may have failed")
    if verbose:
        print("User prompt: ", prompt)
        print("Prompt tokens: ", response.usage_metadata.prompt_token_count)
        print("Response tokens: ", response.usage_metadata.candidates_token_count)
    print(response.text)
    print(response.function_calls)

    if response.function_calls is not None:
        for call in response.function_calls:
            f"Calling function: {call.name}({call.args})"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    main(messages, args.verbose)
