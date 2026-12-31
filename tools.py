from datetime import datetime
import json
import requests
from Utilities.utilities import log
from rag import search_documents

def run_tool(tool_call):
    function_name = tool_call.function.name
    try:
        function_args = json.loads(tool_call.function.arguments or "{}")
        log(f" 🔧 Calling tool: {function_name} with args: {function_args}")
        function_to_call = FUNCTION_NAME_TO_FUNTION_MAP[function_name]
        function_response = function_to_call(**function_args) # ** -> dictionary to arguments for the func
    except Exception as e:
        function_response = f"Error while running {function_name} : {e}"

    log(f"    ⤷ {function_response}")
    return str(function_response)

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status() #This will raise HTTPError if something goes wrong
    return response.text

def get_user_city():
    return "Agra"

def search_knowledge_base(query):
    result = search_documents(query, top_k=3)
    log(f"    ⤷ knowledgeBase Search {query}")
    for r in result:
        log(f"    ⤷ {r['score']:.2f} : {r['source'][:100]}...")

    blocks = []

    for r in result:
        sourcefile = r['source']
        chunk_text = r['text']
        header = f"[{sourcefile}]"
        block = f"{header}\n{chunk_text}"
        blocks.append(block)
              
    return "\n\n".join(blocks)

TOOLS = [
    {
        "type": "function",
        "function" : {
            "name": "get_current_time",
            "description": "Returns the current date and time as IST",
            "parameters": {
                "type": "object",
                "properties": {},
            }
        }
    },
    {
        "type": "function",
        "function" : {
            "name": "get_city_weather",
            "description": "Returns the current weather of a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "desciption": "city to get the weather for"
                    }
                },
            },
            "required": ["city"],
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_user_city",
            "desciption": "returns the city of the current user",
            "parameters": {
                "type": "object",
                "properties": {},
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "desciption": "Searches the Zorvex Technologies comapny knowledge base: leave, medical, HR, hiring, tech, incidents, reports and travel policies. Use it for any question about company policies, procedures, or information. Returns the most relevant documents from the knowledge base.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The user's question, rewritten as a short, self-contained search query."
                    }
                },
            },
            "required": ["query"],
        }
    }  
]


FUNCTION_NAME_TO_FUNTION_MAP = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "get_user_city": get_user_city,
    "search_knowledge_base": search_knowledge_base
}