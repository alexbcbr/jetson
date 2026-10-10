import requests
from dotenv import load_dotenv

from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool

load_dotenv()

@tool('get_wather', description='Return weather information for a given city', return_direct=False)
def get_weather(city: str) -> str:
    response = requests.get(f"http://wttr.in/{city}?format=j1")
    return response.json()

llm = init_chat_model(
    'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
    model_provider='bedrock_converse',
)

agent = create_agent(
    model = llm,
    tools = [get_weather],
    system_prompt = "You're a helpful weather assistant, who always cracks jokes and remaining helpful"
)

response = agent.invoke({
    "messages": [
        {"role": "user", "content": "What's the weather in Seattle?"}
    ]}
)

print(response)
print(response['messages'][-1].content)
