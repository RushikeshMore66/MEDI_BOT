from langchain_groq import ChatGroq
from safty_propmt import SYSTEM_PROMPT
import os

api_key=os.getenv("GROQ_API_KEY")
llm=ChatGroq(
    api_key=api_key,
    model_name="llama-3.3-70b-versatile",
    temperature=0.2
)

def generate_answer(context,user_query):
    prompt=f"""
    
    Context:
    {context}
    
    Question:
    {user_query}

    """
    return llm.invoke(prompt,system_prompt=SYSTEM_PROMPT)