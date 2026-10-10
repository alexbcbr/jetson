from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, ModelResponse, wrap_model_call
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from langchain.agents.middleware import AgentMiddleware, AgentState, SummarizationMiddleware
from dataclasses import dataclass
from langchain.chat_models import init_chat_model
import time

@dataclass
class Context:
    user_role: str
    
class HooksDemo(AgentMiddleware):
    
    def __init__(self):
        super().__init__()
        self.start_time = 0.0
        
    def before_agent(self, state: AgentState, runtime):
        self.start_time = time.time()
        print('before agent triggered')

    def before_model(self, state: AgentState, runtime):
        print('before model triggered')

    def after_model(self, state: AgentState, runtime):
        print('after model triggered')

    def after_agent(self, state: AgentState, runtime):
        print('after agent triggered: ', time.time() - self.start_time)
    
    
llm_basic = init_chat_model(
    'us.anthropic.claude-haiku-4-5-20251001-v1:0',
    model_provider='bedrock_converse',
)   

llm_adv = init_chat_model(
    'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
    model_provider='bedrock_converse',
)

@wrap_model_call
def dynamic_model_selection(request: ModelRequest, handler) -> ModelResponse:
    message_count = len(request.state['messages'])
    if message_count > 3:
        request = request.override(model=llm_adv)
    else:
        request = request.override(model=llm_basic)
    return handler(request)
    
agent = create_agent(
    model = llm_basic,
    middleware = [HooksDemo(), dynamic_model_selection, SummarizationMiddleware(
        model=llm_basic,
        trigger=('tokens', 4000),
        message_to_keep = 20,
        summary_prompt = 'Summarize the most important key points that are relevant for this conversation'
    )]
)

response = agent.invoke(
    {"messages": [
        SystemMessage("You are a helpful assistant"),
        HumanMessage("What is 1 + 2 ?"),
        HumanMessage("What is 4 + 5 ?"),
        HumanMessage("What is capital of France ?"),
        HumanMessage("Whos was best soccer player Maradona or Pele ?")
    ]}
)

print(response['messages'][-1].content)
print(response['messages'][-1].response_metadata['model_name'])
