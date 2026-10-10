import asyncio

from dataclasses import dataclass

import requests
from dotenv import load_dotenv
from pydantic import BaseModel

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

from langchain.tools import tool, ToolRuntime
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

load_dotenv()

client = MultiServerMCPClient({
    "weather": {
        "command": "python",
        "args": ["hello_mcp_server.py"],
        "transport": "stdio",
    }
})

async def main():
    
    llm = init_chat_model(
        'us.anthropic.claude-sonnet-4-5-20250929-v1:0',
        model_provider='bedrock_converse',
        temperature=0.3
    )
    
    agent = create_agent(
        model = llm,
        tools = await client.get_tools()
    )
    
    result = await agent.ainvoke({
        "messages": [
            {"role": "user", "content": "How is the weather in Seattle?"}
        ]}
    )
    
    print(result["messages"][-1].content)
    
if __name__ == "__main__":
    print("begining")
    asyncio.run(main())
    print("end")