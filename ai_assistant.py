from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, FUNCTION_NAME_TO_FUNTION_MAP
from Utilities.utilities import log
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

        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages = messages,
            tools=TOOLS,
        )
        
        msg = response.choices[0].message 

        if not msg.tool_calls: 
            break

        log(f"Step {step+1}: Model requested: {len(msg.tool_calls)} tool calls")
        messages.append(msg)

        #call each tool and append the response to messages
        for tool_call in msg.tool_calls: 
            function_name = tool_call.function.name
            try:
                function_args = json.loads(tool_call.function.arguments or "{}")
                log(f" 🔧 Calling tool: {function_name} with args: {function_args}")
                function_to_call = FUNCTION_NAME_TO_FUNTION_MAP[function_name]
                function_response = function_to_call(**function_args) # ** -> dictionary to arguments for the func
            except Exception as e:
                result = f"Error while running {function_name} : {e}"

            log(f"    ⤷ {function_response}")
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
        print("🤖 Assistant: " + fallback)
        continue

    messages.append({
        "role": "assistant",
        "content": msg.content
    })

    print("🤖 Assistant: " + (msg.content or "") )


