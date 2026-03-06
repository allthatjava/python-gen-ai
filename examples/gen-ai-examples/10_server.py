from fastapi import FastAPI, Body
from ollama import Client

app = FastAPI()
client = Client(
    host="http://localhost:11434"
)

@app.get("/")
def read_root():
    return {"Hello":"World"}
    
@app.get("/contact")
def read_contact():
    return {"name":"Brian", "email":"allthatjava@yahoo.ca"}


@app.post("/chat")
def chat(
        message: str = Body(..., description="The Message")
):
    response = client.chat(
        model="my-gemma3-model:latest",
        messages= [
            {"role":"user", "content": message}
        ]
        )
    
    return {"response": response.message.content}