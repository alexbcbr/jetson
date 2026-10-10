import warnings
warnings.filterwarnings("ignore", message=".*langchain-community.*")

from langchain_aws import BedrockEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.tools import create_retriever_tool
from langchain.chat_models import init_chat_model

from langchain.agents import create_agent

embeddings_c = BedrockEmbeddings(
    model_id="cohere.embed-english-v3",
    region_name="us-east-1",
)

llm = init_chat_model(
    'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
    model_provider='bedrock_converse',
)

texts = [
    'Apple makes very good computers',
    'I believe Apple is innovative',
    'I love apples',
    'I am fan of Macbooks',
    'I enjoy oranges',
    'I like Lenovo Thinkpads',
    'I think pears taste very good.'
    'I don\'t like grapes'
]

vector_store = FAISS.from_texts(texts, embedding=embeddings_c)

import json
#results = vector_store.similarity_search('Apples are my favorite food', k=3)
#print(json.dumps([doc.dict() for doc in results], indent=2))

#results = vector_store.similarity_search('What fruits this person like', k=3)
#print(json.dumps([doc.dict() for doc in results], indent=2))

retriever = vector_store.as_retriever(search_kwargs={'k': 3})

retriever_tool = create_retriever_tool(retriever, name='kb_search', description='Search the knowledge base that contains personal preferences about fruits, food, and computers')

agent = create_agent(
    model = llm,
    tools = [retriever_tool],
    system_prompt = "You're a helpful assistant. For questions related to fruits use kb_search tool before answering any question. Use the retrieved context to answer succinctly."
)

response = agent.invoke({
    "messages": [
        {"role": "user", "content": "What are the fruits this person like and dislike?"}
    ]}
)

print(response['messages'][-1].content)
