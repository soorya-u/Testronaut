from langchain.agents import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import SystemMessagePromptTemplate

llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro")

