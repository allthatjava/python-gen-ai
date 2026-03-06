from dotenv import load_dotenv
from openai import OpenAI

import json

load_dotenv()

client = OpenAI()

SYSTEM_PROMPT="""
Only answer the coding related questions. Do not answer anything else. If asked, just say sorry

Rule:
- Strictly follow the output in JSON format

Output Format:
{{
"code": "string" or null,
"isCodingQuestion": boolean
}}

Examples:
Q: Can yo explain a+b whole square?
A:{ "code": null, "isCodingQuestion": false }

Q: Hey, Write a code in python for adding two numbers.
A:{ "code": "def add(a, b):
    return a+b", "isCodingQuestion": true }
"""

# response = client.chat.completions.create(                                     # Here are different
#     model="gpt-4.1", 
#     messages=[
#         {"role": "system", "content": SYSTEM_PROMPT},
#         # {"role": "user", "content":"Can you code a python program that can print hello"}
#         {"role": "user", "content":"CAn you write a javascript code to tell a joke"}
#         # {"role": "user", "content":"CAn you help me solve the a+b whole square"}
#     ]
# )
response = client.chat.completions.create(
    model="gpt-4.1",                                       # Here are different
     messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Get me python code that add a+b result"}
     ]
)

# print(response.choices[0].message.content)

response_str = response.choices[0].message.content

print("Whole response:", response_str)

data = json.loads(response_str)

print("Code:", data["code"])