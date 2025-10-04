import sys, os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import *
from call_function import *

def main():
    load_dotenv()

    args = []
    verbose = "--verbose" in sys.argv
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: pyhton main.py "How do I build a calculator app?"')
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)

    if verbose:
        print(f"User prompt: {user_prompt}\n")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]
    for i in range(20):
        try:
            result = generate_content(client, messages, verbose)
            if result:
                print("Final response:")
                print(result)
                break
        except Exception as e:
            print(f"some error occured: {e}")
        
def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001", 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
        ),
    )
    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
    
    if response.candidates:
        for candiate in response.candidates:
            messages.append(candiate.content)

    if not response.function_calls:
        return response.text
    
    function_responses = []
    for function_call in response.function_calls:
        function_call_result = call_function(function_call, verbose)
        
        if function_call_result.parts[0].function_response.response is None:
            raise Exception(f"No function response for {function_call}")
        if verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")

        function_responses.append(function_call_result.parts[0])

    if not function_responses:
        raise Exception("no function reponses generated, exiting.")
    
    messages.append(types.Content(role="user", parts=function_responses))
        
    #return response
    

if __name__ == "__main__":
    main()
