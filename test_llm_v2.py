import os
import sys
from dotenv import load_dotenv
print("Loading .env...", flush=True)
load_dotenv()
print(".env loaded.", flush=True)

print("Importing ChatGoogleGenerativeAI...", flush=True)
from langchain_google_genai import ChatGoogleGenerativeAI
print("Import success!", flush=True)

print("Initializing LLM...", flush=True)
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
print("LLM Initialized.", flush=True)

print("Invoking LLM...", flush=True)
try:
    res = llm.invoke("Hi")
    print("Response:", res.content, flush=True)
except Exception as e:
    print("Error:", str(e), flush=True)
