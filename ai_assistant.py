# standard library imports
import os
from types import SimpleNamespace

# third party imports
from openai import OpenAI, chat
from dotenv import load_dotenv

# local modules
from tools import TOOLS, run_tool
from Utilities.utilities import log
from memory import list_chats, load_chat, save_chat

load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"), 
    api_key=os.getenv("API_KEY")
)

messages = []
chat_file_path = None #None means a new chat that is not saved yet

#safety limit: the max number of model rounds for ONE user question
MAX_STEPS = 5

SYSTEM_MESSAGE=({
    "role" : "system",
    "content": """You are a helpful, humble assistant for Zorvex Technologies employees. "
        "Answer general questions (programming, science, advice) from your own knowledge. "
        "Use get_current_time, get_city_weather and get_user_city only for the current time, "
        "the weather, or the user's city. "

        "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, "
        "tech processes, incident reports or travel expenses, "
        "you MUST first call search_knowledge_base. "

        "Answer company questions ONLY from the text that search_knowledge_base returns. "
        "Do not use outside knowledge for company facts. "

        "After the answer, cite the source like (leave_policy.txt #3). "

        "If the returned text does not contain the answer, say exactly: "
        "I could not find this in the company knowledge base. "

        "Keep answers under 100 words."""
})

messages=[SYSTEM_MESSAGE]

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

# Print the saved chats as a numbered list
def show_chats(chats):
    chat_number = 1
    for chat in chats:
        title = chat["title"]
        count = chat["count"]
        updated = chat["updated"]

        print(f"{chat_number}. {title} - {count} messages (Last updated): {updated}")

#Before starting the chat, offer the user to resume the last message
existing_chats = list_chats()

if existing_chats:
    last_chat = existing_chats[0]
    answer = input(f"\n💬 Continue last chat '{last_chat['title']}'? (y/n): ")

    if answer.lower() == "y":
        data = load_chat(last_chat['path'])
        if data is not None:
            messages = [SYSTEM_MESSAGE] + data["messages"]
            chat.file_path = last_chat['path']
            print(f"Loaded {len(data['messages'])} messages from chat '{last_chat['title']}'")
        else:
            print("Failed to load the selected chat.")

#chat loop start
while True : 

    user_input = input("\n👦 PRASHANT: ")

    if user_input.lower() in ["exit","quit", "bye", "goodbye"]:
        break

    # now user can also /new or /resume or /chats
    command = user_input.strip().lower()
    if command == "/new":
        messages = [SYSTEM_MESSAGE]
        chat_file_path = None
        print("Started a new chat. Old one is still saved in memory. You can /resume it later.")
        continue

    if command == "/chats":
        chats = list_chats()
        if chats:
            show_chats(chats)
        else:
            print("No saved chats found.")
        continue

    if command == "/resume":
        chats = list_chats()
        if not chats:
            print("No chats to resume")
            continue
        show_chats(chats)
        choice = input(
        "Enter the chat number to resume (Press Enter to cancel): ").strip()

        if not choice:
            continue

        if not choice.isdigit() or not (1 <= int(choice) <= len(chats)):
            print("Cancelled. Invalid Choice")
            continue

        picked_chat = chat[int(choice) - 1]
        data = load_chat(picked_chat["path"])
        if data is None:
            print("That chat could not be loaded")
            continue

        messages = [SYSTEM_MESSAGE] + data["messages"]
        chat_file_path = picked_chat["path"]
        print(f"Resumed: {picked_chat["title"]} ({len(data['messages'])} messages)")
        continue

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
    #when tool calling fails
    else:
        # Ran out of steps: The model never gave the final answer
        fallback = "Sorry, I could not finish this within the step limit"
        messages.append({
            "role": "assistant",
            "content": fallback
        })
        print("🤖 Assistant: " + fallback)
        chat_file_path = save_chat(chat_file_path, messages[1:])
        continue
    #otherwise maintain history
    messages.append({
        "role": "assistant",
        "content": full_response
    })
    chat_file_path = save_chat(chat_file_path, messages[1:])



