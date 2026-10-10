import uuid

from typing import TypedDict, Annotated, Literal

from pydantic import BaseModel, Field

from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver

from langchain_core.vectorstores import InMemoryVectorStore
from langchain_core.documents import Document
from langchain_aws import BedrockEmbeddings

from langgraph.types import interrupt, Command

from dotenv import load_dotenv

import os
import subprocess

load_dotenv()

#us.anthropic.claude-haiku-4-5-20251001-v1:0
#us.anthropic.claude-sonnet-4-5-20250929-v1:0

llm = init_chat_model(
    'us.anthropic.claude-haiku-4-5-20251001-v1:0',
    model_provider='bedrock_converse',
    temperature=0.1
)

embeddings_c = BedrockEmbeddings(
    model_id="cohere.embed-english-v3",
    region_name="us-east-1",
)

KNOWLEDGE = [
    "NeuralNine is a Youtube channel focused on programming, AI and sofwtare engineering",
    "Langgraph is a library for building stateful, multi-agents applications on top of langchain",
    "A StateGrph is a langraph defines nodes and edges that operate on shared type state",
    "Checkpointers like InMemorySaver let Langrgraph persist conversation state across invocations using thread_id",
    "RAG combines a retriever over a knowdlege base with an LLM to ground answers in source document"
]

vector_store = InMemoryVectorStore(embedding=embeddings_c)
vector_store.add_documents([Document(page_content=text) for text in KNOWLEDGE])

class IntentClassifier(BaseModel):
    message_intent: Literal['chat', 'knowledge', 'code'] = Field(..., description='Classify whether the use wants to just chat, ask for knowledge or change code in the project.')

class State(TypedDict):
    messages: Annotated[list, add_messages]
    message_intent: str | None
    next_node = str | None
    
def accept_coding(state: State):
    user_prompt = state['messages'][-1].content
    decision = interrupt(f'About to run Claude Code with request:\n\n{user_prompt}\n\n Approve? (yes/no ot type a revised request)')
    text = str(decision).strip().lower()
    if text in ['y', 'yes', 'approve', 'ok']:
        return {'next_node': 'coding_agent'}
    if text in ['n', 'no', 'deny', 'cancel']:
        return {'messages': [{'role': 'assistant', 'content': 'Coding request was denied by the user.'}], 'next_node': 'denied'}
    
    return {'messages': [{'role': 'user', 'content': text}], 'next_node': 'accept_coding'}


def classify_intent(state: State):
    structure_llm = llm.with_structured_output(IntentClassifier)
    result = structure_llm.invoke([
        {'role': 'system', 'content': 'Determine / classify whether the user wants to chat ("chat"), retrieve knwoledge ("knowledge") or change code ("code").'},
        {'role': 'user', 'content': state['messages'][-1].content}
    ])
    return {'message_intent': result.message_intent}

def prompt_llm(state: State):
    print("*** Chat ***")
    messages = [{'role': 'system', 'content': 'You are a talkative chatbot for fun. Be nice'}] + state['messages']
    response = llm.invoke(messages)
    return {'messages': [{'role': 'assistant', 'content': response.content}]}

def prompt_rag(state: State):
    print("*** RAG ***")
    query = state['messages'][-1].content
    documents = vector_store.similarity_search(query, k=2) ## similarity search needs numpy
    
    context = '\n'.join(f' - {doc.page_content}' for doc in documents)
    
    messages = [{'role': 'system', 'content': f'You are a RAG Agent. Answer the user using only the context below. If the answer is not in it, say you do not know.\n{context}'}] + state['messages']
    response = llm.invoke(messages)
    return {'messages': [{'role': 'assistant', 'content': response.content}]}

def prompt_code(state: State):
    print("*** Code ***")
    user_prompt = state['messages'][-1].content
    workspace = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'workspace')
    
    result = subprocess.run (
        ['claude', '-p', user_prompt, '--permission-mode', 'acceptEdits'],
        cwd=workspace,
        capture_output=True,
        text=True
    )
    
    output = result.stdout.strip() or result.stderr.strip() 
    
    return {'messages': [{'role': 'assistant', 'content': output}]}

graph_builder = StateGraph(State)
graph_builder.add_node('classifier', classify_intent)
graph_builder.add_node('chat_agent', prompt_llm)
graph_builder.add_node('rag_agent', prompt_rag)
graph_builder.add_node('coding_agent', prompt_code)
graph_builder.add_node('accept_coding', accept_coding)

graph_builder.add_edge(START, 'classifier')
graph_builder.add_conditional_edges('accept_coding', lambda state: 'end' if state.get('next_node') == 'denied' else state['next_node'], {'end': END, 'coding_agent': 'coding_agent', 'accept_coding': 'accept_coding'})
graph_builder.add_conditional_edges('classifier', lambda state: state['message_intent'], {'chat': 'chat_agent', 'knowledge': 'rag_agent', 'code': 'accept_coding'})
graph_builder.add_edge('chat_agent', END)
graph_builder.add_edge('rag_agent', END)
graph_builder.add_edge('coding_agent', END)

checkpointer = InMemorySaver()

graph = graph_builder.compile(checkpointer= checkpointer)

graph.get_graph().draw_mermaid_png(output_file_path='graph.png')

config = {'configurable': {'thread_id': uuid.uuid4}}

while True:
   user_message = input('Enters message:')
   response = graph.invoke({'messages': [{'role': 'user', 'content': user_message}]}, config=config)
   
   while '__interrupt__' in response:
       prompt = response['__interrupt__'][0].value
       decision = input(f'{prompt}\n> ')
       response = graph.invoke(Command(resume=decision), config=config)
   
   print(response)
   print(response['messages'][-1].content)

