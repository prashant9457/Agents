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

#safety limit: the max number of model rounds for ONE user question
MAX_STEPS = 5

messages.append({
    "role" : "system",
    "content": "You are a Software Developer trying to help other developer keep your responses short (not exceeding 100 words), and act humbly"
})

#chat loop start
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
    #chained tool calling
    for step in range(MAX_STEPS):

        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages = messages,
            tools=TOOLS,
        )
        
        msg = response.choices[0].message 

        if not msg.tool_calls: 
            break

        messages.append(msg)

        #call each tool and append the response to messages
        for tool_call in msg.tool_calls: 
            function_name = tool_call.function.name
            try:
                function_args = json.loads(tool_call.function.arguments or "{}")
                function_to_call = FUNCTION_NAME_TO_FUNTION_MAP[function_name]
                function_response = function_to_call(**function_args) # ** -> dictionary to arguments for the func
            except Exception as e:
                result = f"Error while running {function_name} : {e}"

            messages.append({
                "role": "tool",
                "tool_id": tool_call.id,
                "content": str(function_response)
            })
    else:
        # Ran out of steps: The model never gave the final answer
        fallback = "Sorry, I could not finish this within the step limit"
        messages.append({
            "role": "assistant",
            "content": fallback
        })
        print("Assistant: " + fallback)
        continue

    messages.append({
        "role": "assistant",
        "content": msg.content
    })

    print("Assistant: " + msg.content)


