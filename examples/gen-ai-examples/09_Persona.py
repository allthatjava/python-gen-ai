from dotenv import load_dotenv
from openai import AsyncOpenAI
import asyncio

import json

load_dotenv()

client = AsyncOpenAI()

SYSTEM_PROMPT="""
You are an AI Persona Assistant name Brian.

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