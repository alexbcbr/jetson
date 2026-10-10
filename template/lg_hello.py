import uuid

from langchain.chat_models import init_chat_model
from langgraph.graph import MessagesState, StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

llm = init_chat_model(
    'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
    model_provider='bedrock_converse',
    temperature=0.3
)

def prompt_llm(state: MessagesState):
    response = llm.invoke(state['messages'])
    return {'messages': [response]}

graph_builder = StateGraph(MessagesState)

graph_builder.add_node(prompt_llm)
graph_builder.add_edge(START, 'prompt_llm')
graph_builder.add_edge('prompt_llm', END)

checkpointer = InMemorySaver()
graph = graph_builder.compile(checkpointer=checkpointer)

config = {'configurable': {'thread_id': uuid.uuid4()}}

while True:
    user_message = input('Enters message:')
    response = graph.invoke({'messages': [{'role': 'user', 'content': user_message}]}, config=config)

    print("******")
    print(response)
    print(response['messages'][-1].content)