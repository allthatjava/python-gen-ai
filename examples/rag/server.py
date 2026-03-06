from dotenv import load_dotenv
from fastapi import FastAPI, Query
from .client.rq_client import queue
from .queue.worker import process_query, init_load

app = FastAPI()

@app.get("/")
def root():
    return {"status":"Server is up and running"}

@app.post("/chat")
def chat(query:str = Query(...,description="The user query to process")):
    job = queue.enqueue(process_query, query)

    return {"status":"queue", "job_id":job.id}

@app.get("/job-status")
def get_result(job_id:str = Query(..., description="The id of the job to retrieve")):

    print("Queue:",queue)

    job = queue.fetch_job(job_id)

    result="Not Found"
    if job != None:
        result = job.return_value()

    return {"result":result}

@app.get("/loading")
def load_docs():
    queue.enqueue(init_load)

    return {"Status":"Docuemnt loading started..."}