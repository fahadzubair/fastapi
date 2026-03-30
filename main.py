from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
import json
from typing import Optional

class JobUpdate(BaseModel):
    job_title: Optional[str] = None
    company_name: Optional[str] = None
    job_url: Optional[str] = None
    job_description: Optional[str] = None
    job_location: Optional[str] = None
    job_posted_platform: Optional[str] = None

# DB Connection
from sqlalchemy import create_engine

DATABASE_URL = "postgresql://username:password@localhost:5432/jobs_db"

engine = create_engine(DATABASE_URL)

FILE_NAME = "jobs.json"

def load_jobs():
    with open(FILE_NAME, "r") as f:
        return json.load(f)

def save_jobs(jobs):
    with open(FILE_NAME, "w") as f:
        json.dump(jobs, f, indent=4)

jobs = load_jobs()

app = FastAPI()

# fake database
#jobs = []
#job_id_counter = 1

class JobHunt(BaseModel):
    job_title: str
    company_name: str
    job_url: str
    job_description: str
    job_location: str
    job_posted_platform: str

# CREATE
@app.post("/jobs")
def create_job(job: JobHunt):
    global job_id_counter

    new_job = job.dict()

    new_id = max([job["id"] for job in jobs], default=0) + 1
    new_job["id"] = new_id

    new_job["created_at"] = datetime.now().isoformat()

    jobs.append(new_job)
    save_jobs(jobs)
    job_id_counter += 1

    return new_job


# READ ALL
@app.get("/jobs")
def get_jobs():
    return jobs


# READ ONE
@app.get("/jobs/{job_id}")
def get_job(job_id: int):
    for job in jobs:
        if job["id"] == job_id:
            return job
    return {"error": "Job not found"}

@app.get("/jobs/location/{location}")
def get_jobs_by_location(location: str):
    print(jobs)
    return [
        job for job in jobs
        if location.lower() in job["job_location"].lower()
    ]
# UPDATE
@app.put("/jobs/{job_id}")
def update_job(job_id: int, updated_job: JobHunt):
    for job in jobs:
        if job["id"] == job_id:
            job.update(updated_job.dict())
            save_jobs(jobs)
            return job
    return {"error": "Job not found"}

# DELETE
@app.delete("/jobs/{job_id}")
def delete_job(job_id: int):
    for job in jobs:
        if job["id"] == job_id:
            jobs.remove(job)
            save_jobs(jobs)   # ← update jobs.json
            return {"message": "Job deleted"}
    return {"error": "Job not found"}

@app.patch("/jobs/{job_id}")
def update_job_partial(job_id: int, updated_job: JobUpdate):
    for job in jobs:
        if job["id"] == job_id:
            for key, value in updated_job.dict(exclude_unset=True).items():
                job[key] = value
            save_jobs(jobs)
            return job
    return {"error": "Job not found"}