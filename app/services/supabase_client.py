from app.supabase_client import supabase
from fastapi import HTTPException

class SupabaseService:
    """Handles all Supabase-related operations."""

    @staticmethod
    def log_event(call_id: str, event_type: str, payload: dict | None = None):
        try:
            data = {"call_id": call_id, "kind": event_type, "meta": payload}
            res = supabase.table("call_events").insert(data).execute()
            return res.data
        except Exception as ex:
            raise HTTPException(status_code=500, detail=f"Supabase error: {ex}")        