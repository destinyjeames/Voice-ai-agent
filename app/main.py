from fastapi import FastAPI, Request, HTTPException
from app.models import LogEvent
from app.services.supabase_client import SupabaseService
from app.services.calender_client import CalendarService
from datetime import datetime, timedelta

app = FastAPI(title="AI Receptionist", version="1.0")

# ---- SUPABASE ----
@app.post("/log-event")
def log_event(e: LogEvent):
    db = SupabaseService()
    inserted = db.log_event(e.call_id, e.event_type, e.payload)
    return {"status": "ok", "inserted": inserted}

# ---- GOOGLE CALENDAR ----
@app.get("/authorize")
def authorize():
    "Return the Google OAuth authorization URL."
    cal = CalendarService()
    return {"auth_url": cal.authorize()}


@app.get("/oauth2callback")
def oauth2callback(request: Request):
    """Handle Google OAuth redirect automatically."""
    try:
        full_url = str(request.url)
        cal = CalendarService()
        cal.oauth_callback(full_url)
        return {"message": "✅ Google authorization complete. token.json created."}
    except Exception as e:
        return {"error": str(e)}


@app.post("/book")
def book_appointment():
    try:
    
        "Create a test appointment in the authorized Google Calendar."
        cal = CalendarService()
        event = cal.book_event("Dental Cleaning", datetime.now() + timedelta(hours=1))
        return {"status": "ok", "event_id": event.get("id")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))