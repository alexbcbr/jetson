import requests
from dotenv import load_dotenv

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, AIMessage, SystemMessage

load_dotenv()

llm = init_chat_model(
    model='us.anthropic.claude-sonnet-4-5-20250929-v1:0',
    model_provider='bedrock_converse',
    temperature=0.1
)

conversation = [
    SystemMessage("You are a helpful assistant for questions regarding programming"),
    HumanMessage('What is Python?'),
    AIMessage('Python is an interpreted programming language'),
    HumanMessage('When was it releasesed?')   
]

response = llm.invoke(conversation)

print(response.content)

