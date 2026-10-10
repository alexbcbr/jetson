from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
import requests

load_dotenv()

mcp = FastMCP("weather")

@mcp.tool()
def locate_user(user_id: str) -> str:
    """ Look up a user city based on the context """
    match user_id:
        case 'ABC123':
            return 'Vienna'
        case 'XYZ456':
            return 'Seattle'
        case _:
            return 'Unknown'

@mcp.tool()
def get_weather(city: str) -> str:
    """Get the weather"""
    return "It's a cloudy day"

mcp.run(transport='stdio')

