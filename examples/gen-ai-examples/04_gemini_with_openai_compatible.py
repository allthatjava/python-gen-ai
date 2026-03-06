from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY") # either here or Environment Variables GEMINI_API_KEY
    base_url="https://generativelanguage.googleapis.com/v1beta/"    # Here
)

response = client.chat.completions.create(
    model="gemini-2.5-flash",                                       # Here are different
    messages=[
        {"role": "system", "content": "You are an expert in Maths and only and only math related questions. IF the query is not related to maths, just say sorry and do not answer"},
        # {"role": "user", "content":"Can you code a python program that can print hello"}
        {"role": "user", "content":"CAn you help me solve the a+b whole square"}
    ]
)

print(response.choices[0].message.content)