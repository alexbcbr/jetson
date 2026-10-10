from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langsmith import traceable

load_dotenv()

@traceable
def count_words(text):
    return len(text.split())

@traceable
def describe(text: str):
    word_count = count_words(text)
    
    llm = init_chat_model(
        model='us.anthropic.claude-sonnet-4-5-20250929-v1:0',
        model_provider='bedrock_converse',
    )

    response = llm.invoke(f'Is this text long? It has {word_count} words')

    return response.content

print(describe('This is an awesome example'))