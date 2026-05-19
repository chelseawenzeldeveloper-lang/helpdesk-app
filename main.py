from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
DB="helpdesk.db"
app=FastAPI(title="HelpDesk Lite API")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
class TicketCreate(BaseModel):
    requester:str
    department:str
    issue:str
    priority:str="Medium"
class TicketUpdate(BaseModel):
    status:str
def connect():
    conn=sqlite3.connect(DB); conn.row_factory=sqlite3.Row; return conn
def setup():
    with connect() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS tickets (id INTEGER PRIMARY KEY AUTOINCREMENT, requester TEXT NOT NULL, department TEXT NOT NULL, issue TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Open', created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
setup()
@app.get("/tickets")
def list_tickets():
    with connect() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM tickets ORDER BY created_at DESC").fetchall()]
@app.post("/tickets")
def create_ticket(ticket:TicketCreate):
    with connect() as conn:
        cur=conn.execute("INSERT INTO tickets(requester,department,issue,priority) VALUES (?,?,?,?)",(ticket.requester,ticket.department,ticket.issue,ticket.priority))
        return {"id":cur.lastrowid,**ticket.dict(),"status":"Open"}
@app.patch("/tickets/{ticket_id}")
def update_ticket(ticket_id:int,update:TicketUpdate):
    with connect() as conn:
        cur=conn.execute("UPDATE tickets SET status=? WHERE id=?",(update.status,ticket_id))
        if cur.rowcount==0: raise HTTPException(status_code=404,detail="Ticket not found")
        return {"updated":True}
@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id:int):
    with connect() as conn:
        cur=conn.execute("DELETE FROM tickets WHERE id=?",(ticket_id,)); return {"deleted":cur.rowcount}
