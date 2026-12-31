from fastmcp import FastMCP
import requests

mcp = FastMCP("Weather server")

@mcp.tool()
def get_city_weather(city):
    """Returns the current weather of a given city"""
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status() #This will raise HTTPError if something goes wrong
    return response.text

mcp.run()