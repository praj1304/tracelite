import os

import httpx
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .analytics import find_anomalies
from .db import get_db

router = APIRouter()


@router.post("/alerts/check")
def check_and_notify(z: float = 2.0, db: Session = Depends(get_db)):
    found = find_anomalies(db, z)
    url = os.getenv("ALERT_WEBHOOK_URL")
    sent = False
    if found and url:
        try:
            httpx.post(
                url,
                json={
                    "text": "TraceLite found %d anomalies" % len(found),
                    "anomalies": found[:10],
                },
                timeout=5,
            )
            sent = True
        except Exception as e:
            print("webhook failed:", e)
    return {"anomalies": len(found), "webhook_sent": sent}
