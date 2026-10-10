from dotenv import load_dotenv
from langsmith import Client
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

load_dotenv()

client = Client()

def classify_sentiment(text: dict) -> dict:
    llm = init_chat_model(
        'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
        model_provider='bedrock_converse',
        temperature=0.3
    )
    
    response = llm.invoke([
        {"role": "system", "content": "Classify the sentiment of the user text. Return only positive, negative or neutral. Absolutely nothing else"},
        {"role": "user", "content": text['text']}
    ])
    
    return {
        'label': response.content.strip().lower()
    }

def exact_match(outputs: dict, reference_outputs: dict) -> bool:
    return outputs['label'] == reference_outputs['label']

client.evaluate(
    classify_sentiment,
    data='sentiment-dataset',
    evaluators=[exact_match],
    experiment_prefix='sentiment-eval'
)


