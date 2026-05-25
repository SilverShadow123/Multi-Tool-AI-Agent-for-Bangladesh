import os
from langchain_ollama import ChatOllama

os.environ.setdefault("OLLAMA_KEEP_ALIVE", "-1")

llm = ChatOllama(model="gemma4:e4b", temperature=0)
