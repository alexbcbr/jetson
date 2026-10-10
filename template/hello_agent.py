from dataclasses import dataclass

import requests
from dotenv import load_dotenv
from pydantic import BaseModel

from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

load_dotenv()

@dataclass
class Context:
    user_id: str

class ResponseFormat(BaseModel):
    summary: str
    temperatue_celsius: float
    temperatue_farenheit: float
    humidity: float

@tool('locate_user', description='Look up a user city based on the context')
def locate_user(runtime: ToolRuntime[Context]):
    match runtime.context.user_id:
        case 'ABC123':
            return 'Vienna'
        case 'XYZ456':
            return 'Seattle'
        case _:
            return 'Unknown'

@tool('get_wather', description='Return weather information for a given city', return_direct=False)
def get_weather(city: str) -> str:
    """Get the weather"""
    print("MCP weather invoked")
    response = requests.get(f"http://wttr.in/{city}?format=j1")
    return response.json()

llm = init_chat_model(
    'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
    model_provider='bedrock_converse',
    temperature=0.3
)

serde = JsonPlusSerializer(allowed_msgpack_modules=[("__main__", "ResponseFormat")])
checkpointer = InMemorySaver(serde=serde)

agent = create_agent(
    model = llm,
    tools = [get_weather, locate_user],
    system_prompt = "You're a helpful weather assistant, who always cracks jokes and remaining helpful",
    context_schema = Context,
    response_format = ResponseFormat,
    checkpointer = checkpointer
)


config = {'configurable': {'thread_id': '2'}}

response = agent.invoke({
    "messages": [
        {"role": "user", "content": "What's the weather like?"}
    ]},
    config = config,
    context = Context(user_id='ABC123')
)

#print(response)
print(response['structured_response'].summary)
print(response['structured_response'].temperatue_celsius)


response = agent.invoke({
    "messages": [
        {"role": "user", "content": "Is this usual?"}
    ]},
    config = config,
    context = Context(user_id='ABC123')
)

print(response['structured_response'].summary)
print(response['structured_response'].temperatue_celsius)
