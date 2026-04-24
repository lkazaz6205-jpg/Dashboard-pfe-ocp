from __future__ import annotations

import logging
import os
import smtplib
import time
from concurrent.futures import ThreadPoolExecutor
from email.mime.text import MIMEText
from email.utils import formatdate
from typing import Any

import pandas as pd

LOGGER = logging.getLogger("mainvision.notifications")
EXECUTOR = ThreadPoolExecutor(max_workers=2)


def _send_email_sync(subject: str, body: str, to_email: str) -> None:
    """Blocking SMTP send; run this in worker thread."""
    email_user = os.getenv("EMAIL_USER", "").strip()
    email_pass = os.getenv("EMAIL_PASS", "").strip()
    smtp_host = os.getenv("EMAIL_HOST", "smtp.gmail.com").strip()
    smtp_port = int(os.getenv("EMAIL_PORT", "587"))

    if not email_user or not email_pass:
        LOGGER.warning("Email skipped: EMAIL_USER/EMAIL_PASS not configured.")
        return

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = email_user
    msg["To"] = to_email
    msg["Date"] = formatdate(localtime=True)

    with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as server:
        server.starttls()
        server.login(email_user, email_pass)
        server.sendmail(email_user, [to_email], msg.as_string())


def _build_signature(critical_df: pd.DataFrame) -> str:
    """Stable signature to deduplicate repeated critical clusters."""
    keys = []
    for _, row in critical_df.head(5).iterrows():
        sensor = str(row.get("sensor", "")).strip().lower()
        threshold = str(row.get("threshold", "")).strip()
        keys.append(f"{sensor}:{threshold}")
    return "|".join(sorted(set(keys)))


def maybe_notify_critical_alerts(
    alerts_df: pd.DataFrame,
    source_name: str,
    state: dict[str, Any],
) -> None:
    """
    Fire-and-forget email notification for critical alerts.
    - Trigger only on CRITIQUE alerts
    - Dedupe + cooldown to avoid duplicates
    - Non-blocking (worker thread)
    """
    if alerts_df is None or alerts_df.empty or "severity" not in alerts_df.columns:
        return

    critical_df = alerts_df[alerts_df["severity"].astype(str).str.upper() == "CRITIQUE"].copy()
    if critical_df.empty:
        return

    to_email = os.getenv("ALERT_EMAIL_TO", "loubna.choukri18@gmail.com").strip()
    cooldown_sec = int(os.getenv("EMAIL_COOLDOWN_SEC", "900"))  # 15 min by default
    now = time.time()
    signature = _build_signature(critical_df)
    if not signature:
        return

    cooldown_map = state.setdefault("email_cooldowns", {})
    last_sent = float(cooldown_map.get(signature, 0.0))
    if now - last_sent < cooldown_sec:
        LOGGER.info("Email dedup/cooldown active for signature=%s", signature)
        return

    latest = critical_df.sort_values("timestamp", ascending=False).head(1)
    latest_sensor = str(latest.iloc[0].get("sensor", "N/A")) if not latest.empty else "N/A"
    latest_ts = str(latest.iloc[0].get("timestamp", "N/A")) if not latest.empty else "N/A"
    crit_count = len(critical_df)

    subject = f"[OCP MainVision] Critical anomaly detected ({crit_count})"
    body = (
        "Critical anomaly detected in digital twin monitoring.\n\n"
        f"Source file: {source_name}\n"
        f"Critical alerts: {crit_count}\n"
        f"Latest sensor: {latest_sensor}\n"
        f"Latest timestamp: {latest_ts}\n\n"
        "Actions:\n"
        "- Verify engine cooling circuit\n"
        "- Verify oil pump and pressure line\n"
        "- Inspect lubrication level and leak risk\n"
    )

    cooldown_map[signature] = now

    def _task() -> None:
        try:
            _send_email_sync(subject=subject, body=body, to_email=to_email)
            LOGGER.info("Critical alert email sent successfully to %s", to_email)
        except Exception as exc:
            LOGGER.exception("Critical alert email failed: %s", exc)

    EXECUTOR.submit(_task)

