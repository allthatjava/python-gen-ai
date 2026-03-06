from dotenv import load_dotenv
from openai import AsyncOpenAI
import asyncio

import json

load_dotenv()

client = AsyncOpenAI()

SYSTEM_PROMPT="""
Now you're a profesional mathmatitian. You should START, PLAN, and give OUTPUT in JSON format

Rule:
- Strictly follow the output in JSON format

Output Format:
{
"step": "START" | "PLAN" | "OUTPUT",
"content": "string"
}

Examples:
START: Hey, can you solve 2+3*5/10
PLAN: {"step": "PLAN", "content": "Seems like user is interested in math problem"}
PLAN: {"step": "PLAN", "content": "First we must multiply 3*5 which is 15"}
PLAN: {"step": "PLAN", "content": "Now the new equation is 2+15/10"}
PLAN: {"step": "PLAN", "content": "We must perform divide that is 15 /10 = 1.5"}
PLAN: {"step": "PLAN", "content": "Now the new equation is 2+1.5"}
PLAN: {"step": "PLAN", "content": "Now finally let perform the add 3.5"}
PLAN: {"step": "PLAN", "content": "Great, we have solved finally letf with 3.5"}
OUTPUT: {"step": "OUTPUT", "content": "3.5"}
"""

async def execute():
    message_history = [{"role": "system", "content": SYSTEM_PROMPT}]

    input_str = input("Enter math questions:")

    message_history.append({"role": "user", "content": input_str})

    while True:
        # print("Connecting OpenAI...")
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            response_format={"type":"json_object"},
            messages=message_history
        )

        # print("Retrieving answer...")
        raw_result = response.choices[0].message.content
        # print("raw_result", raw_result)
        message_history.append({"role":"assistant", "content": raw_result})

        parsed_result = json.loads(raw_result)

        if parsed_result.get("step") == "START":
            print("Start:", parsed_result.get("content"))
            continue

        elif parsed_result.get("step") == "PLAN":
            print("Thinking...:", parsed_result.get("content"))
            continue

        elif parsed_result.get("step") == "OUTPUT":
            print("ANSWER:", parsed_result.get("content"))
            break
        
        else:
            print("Step is wrong value:", parsed_result.get("step"))

async def main():
    tasks = [execute()]
    await asyncio.gather(*tasks)


asyncio.run(main())