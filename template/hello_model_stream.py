import requests
from dotenv import load_dotenv

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, AIMessage, SystemMessage

load_dotenv()

model = init_chat_model(
    model='us.anthropic.claude-sonnet-4-5-20250929-v1:0',
    model_provider='bedrock_converse',
    temperature=0.1
)


for chunk in model.stream('Hellow, what is Python?'): 
    print(chunk.text, end='', flush=True)


