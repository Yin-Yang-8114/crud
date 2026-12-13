from fastapi import FastAPI,Request,HTTPException
from pydantic import BaseModel,Field
from contextlib import asynccontextmanager
from typing import Literal
import time 
import logging
from DAL import * 



@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db()
    create_table()
    yield
app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request) # wait for the route's response
    ms = round((time.time() - start) * 1000, 1)
    logging.info(request.method + " " + request.url.path + " -> "+ str(response.status_code) + " (" + str(ms) + " ms)")
    return response

logging.basicConfig(
level=logging.INFO,
format="%(levelname)s %(message)s")


class Ticket(BaseModel):
    customer_name:str = Field(min_length=1)
    title:str = Field(min_length=1)
    description:str = Field(min_length=5)
    priority:Literal["LOW","MEDIUM","HIGH"]
    status:Literal["OPEN","IN_PROGRESS","CLOSED"]


@app.post("/tickets",status_code=201)
def create_ticket(ticket:Ticket):
     return insert_ticket(ticket)



@app.get("/tickets")
def get_tickets(priority=None,status=None):
    return select_tickets(priority,status)

@app.get("/tickets/summary")
def get_summary():
    return select_summary()

@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id:int):
    ticket =  select_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404,detail="Ticket not found")
    else:
        return ticket

class Status(BaseModel):
    status:Literal["OPEN","IN_PROGRESS","CLOSED"]

@app.patch("/tickets/{ticket_id}/status")
def update_ticket(ticket_id:int,status:Status):
    ticket = select_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404,detail="Ticket not found")
    current = ticket["status"]
    new = status.status
    if current == new:
        raise HTTPException(status_code=409,detail="can not change to the same status")
    if current == "CLOSED":
        raise HTTPException(status_code=409,detail="can not change close ticket")
    if current == "IN_PROGRESS" and new != "CLOSED":
        raise HTTPException(status_code=409,detail="can not change back")
    return patch_ticket(new,ticket_id)



