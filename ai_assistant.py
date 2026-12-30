# standard library imports
import os
from types import SimpleNamespace

# third party imports
from openai import OpenAI
from dotenv import load_dotenv

# local modules
from tools import TOOLS, run_tool
from Utilities.utilities import log


load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"), 
    api_key=os.getenv("API_KEY")
)

messages = []

#safety limit: the max number of model rounds for ONE user question
MAX_STEPS = 5

messages.append({
    "role" : "system",
    "content": "You are a Software Developer trying to help other developer keep your responses short (not exceeding 100 words), and act humbly"
})

def build_tool_calls_payload(tool_calls):
    '''
    converts our collected tool calls into the dict format
    that the API expects insdie an assistant message.
    '''
    payload = []
    for tool_call in tool_calls:
        payload.append({
            "id": tool_call.id,
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments
            }
        })
    return payload

def stream_chat(messages):
    '''
    streams the model response for the given messages and returns the final response
    and the list of tool calls made by the model.
    '''
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages,
        tools=TOOLS,
        stream=True, #important
    )

    calls = {}   # index -> tool call being built
    label_printed = False # To check if the assistant label has been printed  
    full_response = ""

    #streaming started
    try:
        for chunk in stream:
            if not chunk.choices:  # some servers send chunks with no choices
                continue
            delta = chunk.choices[0].delta

            #1. Content Streaming
            if delta.content:
                if(not label_printed):
                    print("🤖 Assistant: ", end="", flush=True)
                    label_printed = True
                print(delta.content, end="", flush=True)
                full_response += delta.content

            #2. Tool calls 
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")),
                )
                if tc.id:
                    obj.id = tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments
    except KeyboardInterrupt:
        print("\nStreaming interrupted by user.")
        calls = {} #empty the calls when interrupted
        stream.close()

    if label_printed:
        print(flush=True)

    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])

    return full_response, calls_list

#chat loop start
while True : 

    user_input = input("\n👦 PRASHANT: ")

    if user_input.lower() in ["exit","quit", "bye", "goodbye"]:
        break

    messages.append(
        {
            "role":"user",
            "content": user_input
        }
    )
    #chained tool calling
    for step in range(MAX_STEPS):

        full_response, tool_calls = stream_chat(messages)
        
        #msg = response.choices[0].message 

        if not tool_calls: 
            break

        log(f"Step {step+1}: Model requested: {len(tool_calls)} tool calls")

        messages.append({
            "role": "assistant",
            "content": full_response,
            "tool_calls": build_tool_calls_payload(tool_calls)
        })

        #call each tool and append the response to messages
        for tool_call in tool_calls: 
            result = run_tool(tool_call)
            messages.append({ 
                "role": "tool",
                "tool_id": tool_call.id,
                "content": str(result)
            })
    else:
        # Ran out of steps: The model never gave the final answer
        fallback = "Sorry, I could not finish this within the step limit"
        messages.append({
            "role": "assistant",
            "content": fallback
        })
        print("🤖 Assistant: " + fallback)
        continue



