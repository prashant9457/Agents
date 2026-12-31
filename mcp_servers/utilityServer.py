from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server") #server name 

@mcp.tool()  #this method returns a decorator its still a func
def get_current_time():
    """Returns the current date & time as a formatted string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the city where the user lives. Use this when the user asks for "my city"/"my home"/"in my town"etc """
    return "Agra"

mcp.run() #show_banner=True