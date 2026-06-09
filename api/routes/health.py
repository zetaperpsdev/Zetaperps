from fastapi import APIRouter
import time

router = APIRouter()

START_TIME = time.time()


@router.get("/")
def health():
    return {"status": "ok", "uptime_s": round(time.time() - START_TIME)}
