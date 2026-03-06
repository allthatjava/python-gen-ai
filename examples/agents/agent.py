from dotenv import load_dotenv
from openai import AsyncOpenAI
import asyncio
import requests
import httpx
import socket
from pydantic import BaseModel, Field
from typing import Optional
import os

import json

load_dotenv()

client = AsyncOpenAI()

def run_command(cmd:str):
    result = os.system(cmd)
    return result

def get_geo_coord(city:str):
    response = requests.get(f"https://geocoding-api.open-meteo.com/v1/search?name={city}")
    data = response.json()
    if data["results"] and len(data["results"]) > 0:
        for result in data["results"]:
            if result["name"].lower() == city.lower():
                return result["latitude"], result["longitude"]
    
    return "NOT_FOUND", "NOT_FOUND"

async def get_weather(city:str):

    lati, longi = get_geo_coord(city)
    print(f"Lati:{lati}, Longi:{longi}")

    if lati == "NOT_FOUND":
        return "Not valid city"

    # url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lati}&longitude={longi}&current_weather=true"
    # response = requests.get(url, timeout=20)
    print(f"Calling Async call to wttr...")
    transport = httpx.AsyncHTTPTransport(local_address="0.0.0.0")   # Windows issue
    # async with httpx.AsyncClient(timeout=10) as aClient:
    async with httpx.AsyncClient(
        transport=transport, 
        limits=httpx.Limits(max_keepalive_connections=0, max_connections=1)
        ) as aClient:
        response = await aClient.get(url)

    print(f"Got response:"+response.text)
    if response.status_code == 200:
        return f"The weather in {city} is {response.text}"
    
    return "Something went wrong"

available_tools={
    # "get_weather":get_weather,
    "run_command":run_command
}

class MyOutputFormat(BaseModel):
    step: str = Field(..., description="The Id of the step. Example: PLAN, OUTPUT...")
    content: Optional[str] = Field(None, description="Optional string content")
    tool: Optional[str] = Field(None, description="Tool to call")
    input: Optional[str] = Field(None, description="Input param for tools")
    output: Optional[str] = Field(None, description="Output content")

SYSTEM_PROMPT="""
Now you're a profesional mathmatitian. You should START, PLAN, and give OUTPUT in JSON format.
You can also call a tool if required from the list of available tools.
For every tool call wait for the observe step which is the output from the called tool.

Rule:
- Strictly follow the output in JSON output format
- Only run one step at a time.
- The sequence of steps is START (where user gives an input), PLAN (That need to be done),  TOOL (to execute the tool), OUTPUT (final result)

Output Format:
{
"step": "START" | "PLAN" | "OUTPUT" | "TOOL" | "OBSERVE",
"content": "string"
}

AVIALABLE TOOLS:
- get_weather(city:str): Takes city anem as an input string and returns the weather info about the city
- run_command(cmd:str): Takes a system Linux command as string and execute the command on user's system and return the output from the command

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


Examples 2:
START: What is the weather of Delhi
PLAN: {"step": "PLAN", "content": "Seems like user is interested in weather of Delhi in India"}
PLAN: {"step": "PLAN", "content": "Lets seee if we have any available tool from the list of available tools"}
PLAN: {"step": "PLAN", "content": "Great, we have get_weather tool available for this query"}
PLAN: {"step": "PLAN", "content": "I need to call get_weather tool for delhi as input for city"}
PLAN: {"step": "TOOL", "tool": "get_weather", "input": "delhi"}
PLAN: {"step": "OBSERVE", "content": "The temp of delhi is cloudy with 20 C"}
PLAN: {"step": "PLAN", "content": "Great, I got the weather info about Delhi"}
OUTPUT: {"step": "OUTPUT", "content": "The current weather in delhi is 20C"}


Examples 3:
START: create a folder in my system todo_app and "hello" in the test.txt file
PLAN: {"step": "PLAN", "content": "Seems like user wants to create a folder in the system"}
PLAN: {"step": "PLAN", "content": "Lets seee if we have any available tool from the list of available tools"}
PLAN: {"step": "PLAN", "content": "Great, we have run_command tool available for this query"}
PLAN: {"step": "PLAN", "content": "I need to call run_command with necessary system command"}
PLAN: {"step": "TOOL", "tool": "run_command", "input": "mkdir todo_app"}
PLAN: {"step": "OBSERVE", "content": "Check the system directory if todo_app folder created"}
PLAN: {"step": "PLAN", "content": "Now I need to add 'hello' into the file test.txt"}
PLAN: {"step": "TOOL", "tool": "run_command", "input": "echo 'hello' > test.txt"}
PLAN: {"step": "OBSERVE", "content": "Check the file contains that value"}
OUTPUT: {"step": "OUTPUT", "content": "The folder todo_app created and added 'hello' in the test.txt file"}
"""

async def execute():
    message_history = [{"role": "system", "content": SYSTEM_PROMPT}]

    input_str = input("Enter math questions:")

    message_history.append({"role": "user", "content": input_str})

    while True:
        # print("Connecting OpenAI...")
        # response = await client.chat.completions.create(  // Replaced with parse
        response = await client.chat.completions.parse(
            model="gpt-4o-mini",
            # response_format={"type":"json_object"},
            response_format=MyOutputFormat,
            messages=message_history
        )

        # print("Retrieving answer...")
        # raw_result = response.choices[0].message.content  // Replaced with ..parsed below
        # print("raw_result", raw_result)
        # message_history.append({"role":"assistant", "content": raw_result})

        # parsed_result = json.loads(raw_result)
        parsed_result = response.choices[0].message.parsed
        if parsed_result.content != None:
            message_history.append({"role":"assistant", "content": parsed_result.content})

        # if parsed_result.get("step") == "START":  # Replaced with ..parsed
        if parsed_result.step == "START":
            # print("Start:", parsed_result.get("content"))
            print("Start:", parsed_result.content)
            continue

        # elif parsed_result.get("step") == "TOOL": # Replaced with ..parsed
        elif parsed_result.step == "TOOL":
            # tool_to_call = parsed_result.get("tool")
            # tool_to_input = parsed_result.get("input")
            tool_to_call = parsed_result.tool
            tool_to_input = parsed_result.input

            if tool_to_call == "get_weather":
                tool_response = await available_tools[tool_to_call](tool_to_input)
                print(f"Result:{tool_to_call}, ({tool_to_input} = {tool_response})")
                message_history.append({"role":"developer", 
                                        "content": json.dumps(
                                            {"step":"OBSERVE", "tool": tool_to_call, "input": tool_to_input,
                                            "output": tool_response}
                                        )})
                continue

            else:
                tool_response = available_tools[tool_to_call](tool_to_input)
                print(f"Result:{tool_to_call}, ({tool_to_input} = {tool_response})")
                message_history.append({"role":"developer", 
                                        "content": json.dumps(
                                            {"step":"OBSERVE", "tool": tool_to_call, "input": tool_to_input,
                                            "output": tool_response}
                                        )})
                continue

        # elif parsed_result.get("step") == "PLAN":
        elif parsed_result.step == "PLAN":
            # print("Thinking...:", parsed_result.get("content"))
            print("Thinking...:", parsed_result.content)
            continue

        # elif parsed_result.get("step") == "OUTPUT":
        elif parsed_result.step == "OUTPUT":
            # print("ANSWER:", parsed_result.get("content"))
            print("ANSWER:", parsed_result.content)
            break
        
        else:
            # print("Step is wrong value:", parsed_result.get("step"))
            print("Step is wrong value:", parsed_result.step)

async def main():
    tasks = [execute()]
    await asyncio.gather(*tasks)

asyncio.run(main())