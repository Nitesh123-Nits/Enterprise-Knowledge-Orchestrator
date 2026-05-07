import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
print("Initializing LLM...")
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
print("Invoking LLM...")
res = llm.invoke("Hi")
print("Response:", res.content)
