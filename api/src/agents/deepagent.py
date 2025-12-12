import os
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent
from langchain.agents import create_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StoreBackend, StateBackend
from deepagents.middleware import FilesystemMiddleware
from langchain.agents.middleware import TodoListMiddleware
from langgraph.store.memory import InMemoryStore


AGENT_MODEL = os.getenv("AGENT_MODEL", default="qwen3:8b")
GPT_MODE = int(os.getenv("GPT_MODE", default=False))
GPT_MODEL = os.getenv("GPT_MODEL", default="gpt-4o-nano")
GPT_TEMPERATURE = float(os.getenv("GPT_TEMPERATURE", default=0))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if GPT_MODE == 1:
    model = ChatOpenAI(model=GPT_MODEL,
                       temperature=GPT_TEMPERATURE,
                       api_key=OPENAI_API_KEY)
else:
    ollama_kwargs = {
        "base_url": os.getenv('OLLAMA_BASE_URL', default='http://localhost:11434'),
        "model": AGENT_MODEL,
        "reasoning": True,
        "temperature": 0,
        "num_ctx": 8192,
        "num_predict": -1,
        "validate_model_on_init": True
    }
    
    if os.getenv('OLLAMA_API_KEY', default=None):
        ollama_kwargs["client_kwargs"] = {
            "headers": {
                "Authorization": f"Bearer {os.getenv('OLLAMA_API_KEY', default=None)}"
            }
        }
    
    model = ChatOllama(**ollama_kwargs)

store = InMemoryStore()

todo_agent = dict(
    name="todo_agent",
    description="An agent that helps manage and complete tasks using a to-do list.",
    system_prompt="You are a helpful assistant that helps manage and complete tasks using a to-do list.",
    model=model
)

file_agent = dict(
    name="file_agent",
    description="An agent that can read and write files to the filesystem.",
    system_prompt="You are a helpful assistant that can read and write files to the filesystem.",
    model=model
)

agent = create_deep_agent(
    model=model,
    subagents=[todo_agent, file_agent],
    backend=FilesystemBackend(root_dir="./agent_data", virtual_mode=True),
)


# response = model.stream("Hello world")

# for chunk in response:
#     print(chunk.text, end='', flush=True)
# print("\n")

# response = model.invoke("Make entity recognition in the phrase and write down your thinking process into a file in /memories/teste.txt: 'Barack Obama was the 44th president of the United States.'.\nProvide a structured JSON response with entities, their types, and their positions in the text.\nDO NOT INCLUDE ANY EXPLANATIONS OR ADDITIONAL TEXT. ONLY RETURN THE JSON OBJECT.\nExample: Input: 'Steve Jobs co-founded Apple Inc.' Output: {\"entities\": [{\"entity\": \"Steve Jobs\", \"type\": \"Person\", \"start_pos\": 0, \"end_pos\": 10}, {\"entity\": \"Apple Inc.\", \"type\": \"Organization\", \"start_pos\": 24, \"end_pos\": 34}]}\"}]}\nENSURE THAT THE RESPONSE IS ONLY A JSON OBJECT.")
# print(response)

response = agent.stream({"messages": [{"role": "user", "content": "Make entity recognition in the phrase and write down your thinking process into a file in /memories/thinking.txt: 'Barack Obama was the 44th president of the United States.'.\nProvide a structured JSON response with entities, their types, and their positions in the text.\nDO NOT INCLUDE ANY EXPLANATIONS OR ADDITIONAL TEXT. ONLY RETURN THE JSON OBJECT.\nExample: Input: 'Steve Jobs co-founded Apple Inc.' Output: {\"entities\": [{\"entity\": \"Steve Jobs\", \"type\": \"Person\", \"start_pos\": 0, \"end_pos\": 10}, {\"entity\": \"Apple Inc.\", \"type\": \"Organization\", \"start_pos\": 24, \"end_pos\": 34}]}\"}]}\nENSURE THAT THE RESPONSE IS ONLY A JSON OBJECT."}]})

for chunk in response:
    print(chunk, end='', flush=True)
print("\n")

# response = agent.invoke({"messages": [{"role": "user", "content": "What is langchain?"}]})

# print(response)