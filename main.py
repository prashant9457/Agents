from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, FUNCTION_NAME_TO_FUNTION_MAP
import json
import os

load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"), 
    api_key=os.getenv("API_KEY")
)

messages = []

messages.append({
    "role" : "system",
    "content": "You are a Software Developer trying to help other developer keep your responses short (not exceeding 100 words), and act humbly"
})

while True :

    user_input = input("\nPRASHANT: ")


    if user_input.lower() in ["exit","quit", "bye", "goodbye"]:
        break

    messages.append(
        {
            "role":"user",
            "content": user_input
        }
    )

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages = messages,
        tools=TOOLS,
    )

    msg = response.choices[0].message

    if(msg.tool_calls): #If llm asks for a tool call to respond
        messages.append(msg)

        #call each tool and append the response to messages
        for tool_call in msg.tool_calls: 
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments or "{}")

            function_to_call = FUNCTION_NAME_TO_FUNTION_MAP[function_name]
            function_response = function_to_call(**function_args) # ** -> dictionary to arguments for the func

            messages.append({
                "role": "tool",
                "tool_id": tool_call.id,
                "content": str(function_response)
            })

        #2nd call to llm with tool response
        client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages = messages,
            tools=TOOLS,
        )

        msg = response.choices[0].message

    messages.append({
        "role": "assistant",
        "content": msg.content
    })
    print("Assistant: " + msg.content)


