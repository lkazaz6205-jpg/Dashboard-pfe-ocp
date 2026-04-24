from __future__ import annotations

from pydantic import BaseModel


class AlertItem(BaseModel):
    timestamp: str
    sensor: str
    value: float
    threshold: float
    severity: str
    related_failure: str
    action: str


class FileStatus(BaseModel):
    name: str
    loaded: bool
    message: str

