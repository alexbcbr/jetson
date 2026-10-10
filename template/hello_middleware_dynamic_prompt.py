from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, ModelResponse, dynamic_prompt
from dataclasses import dataclass
from langchain.chat_models import init_chat_model

@dataclass
class Context:
    user_role: str
    
@dynamic_prompt
def user_role_prompt(request: ModelRequest) -> str:
    user_role = request.runtime.context.user_role
    base_prompt = 'You are a helpful and very concise assistant'
    
    match user_role:
        case 'expert':
            return f'{base_prompt} Provide detail technical responses.'
        case 'beginner':
            return f'{base_prompt} Keep your explanation simple and basic.'
        case 'child':
            return f'{base_prompt} Explain everything as if you were literally talking to a 5-year old.'
        
llm = init_chat_model(
    'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
    model_provider='bedrock_converse',
)   
    
agent = create_agent(
    model = llm,
    middleware = [user_role_prompt],
    context_schema = Context
)

response = agent.invoke(
    {"messages": [{"role": "user", "content": "Explain PCA?"}]},
    context=Context(user_role='child'),
)

print(response['messages'][-1].content)
