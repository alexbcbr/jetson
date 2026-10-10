import requests
from dotenv import load_dotenv
from langsmith import Client

from langchain.chat_models import init_chat_model

load_dotenv()

client = Client()

prompt = client.pull_prompt('concise_prompt')


def inference(question: str):
    llm = init_chat_model(
        model='us.anthropic.claude-sonnet-4-5-20250929-v1:0',
        model_provider='bedrock_converse',
        temperature=0.1
    )

    response = (prompt | llm).invoke(question)

print(inference("what is python?"))
#inference("what is the capital of France?")
#inference("what is youtube?")
#inference("what is CAB?")



