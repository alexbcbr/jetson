from dotenv import load_dotenv
from langsmith import Client
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

load_dotenv()

client = Client()

def answer_question(input: dict) -> dict:
    llm = init_chat_model(
        'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
        model_provider='bedrock_converse',
        temperature=0.1
    )
    
    response = llm.invoke([
        {"role": "system", "content": 'Answer the question concisely. One answer only. No nuanced multiple answers.'},
        {"role": "user", "content": input['question']}
    ])
    
    return {
        'answer': response.content
    }

def judge(inputs: dict, outputs: dict, reference_outputs: dict) -> bool:
    llm = init_chat_model(
        'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
        model_provider='bedrock_converse',
        temperature=0.3
    )

    response = llm.invoke([
        {
            "role": "user",
            "content": f"""
            Question: {inputs["question"]}
            Expected: {reference_outputs["answer"]}
            Actual: {outputs["answer"]}

            Is there actual answer semmantically correct? Does it focus on exactly the one thing we expect here ? No other info mixed in? 
            Return only YES or NO
            """
        }
    ])

    return response.content.strip().lower() == 'yes'


client.evaluate(
    answer_question,
    data='Elementary Animal Questions',
    evaluators=[judge],
    experiment_prefix='llm_judge_evals'
)


