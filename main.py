import os
import json
import argparse
from dotenv import load_dotenv
from openai import OpenAI
from prompts import system_prompt
from call_function import available_functions, call_function


def main() -> None:
    
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")

    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY environment variable not set")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()
    
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    messages =[
        {"role": "system", "content": system_prompt},
    {
                "role": "user",
                "content": args.user_prompt
            },
    ]
    for x_loop in range(20):
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions,
        )
            
        

        if response.usage is None :
            raise RuntimeError("No use of tokens recorded")
        if args.verbose is True:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")
        message = response.choices[0].message
        messages.append(message)
        if message.tool_calls :
            for call in message.tool_calls:
                result_message = call_function(call, args.verbose)
                if not result_message['content']:
                    raise Exception ("no content")
                if args.verbose:
                    print(f"-> {result_message['content']}")
                messages.append(result_message)
        else:
            print("Response:")
            print(response.choices[0].message.content)
            return 
    print("the program was unable to find an appropriate response in the dedicated time")

if __name__ == "__main__":
    main()
