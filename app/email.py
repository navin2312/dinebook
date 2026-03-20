import os
import asyncio
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)

SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", "noreply@hms.local")


def _build_confirmation_html(guest_name: str, date: str, start_time: str, end_time: str, table_label: str) -> str:
    return f"""
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <h2 style="color: #2c3e50;">Reservation Confirmed</h2>
        <p>Hi {guest_name},</p>
        <p>Your reservation has been confirmed with the following details:</p>
        <table style="border-collapse: collapse; width: 100%;">
            <tr><td style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">Date</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{date}</td></tr>
            <tr><td style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">Time</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{start_time} - {end_time}</td></tr>
            <tr><td style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">Table</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{table_label}</td></tr>
        </table>
        <p style="margin-top: 20px;">Thank you for choosing The Golden Fork!</p>
    </body>
    </html>
    """


def _build_cancellation_html(guest_name: str, date: str, table_label: str) -> str:
    return f"""
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <h2 style="color: #e74c3c;">Reservation Cancelled</h2>
        <p>Hi {guest_name},</p>
        <p>Your reservation on <strong>{date}</strong> at <strong>{table_label}</strong> has been cancelled.</p>
        <p>We hope to see you again soon!</p>
    </body>
    </html>
    """


async def _send_email(to: str, subject: str, html: str):
    if not SMTP_HOST:
        logger.info(f"[Email Mock] To: {to} | Subject: {subject}")
        logger.info(f"[Email Mock] SMTP not configured, skipping send")
        return

    try:
        import aiosmtplib

        msg = MIMEMultipart("alternative")
        msg["From"] = FROM_EMAIL
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(html, "html"))

        await aiosmtplib.send(
            msg,
            hostname=SMTP_HOST,
            port=SMTP_PORT,
            username=SMTP_USER,
            password=SMTP_PASS,
            start_tls=True,
        )
        logger.info(f"Email sent to {to}")
    except Exception as e:
        logger.error(f"Failed to send email to {to}: {e}")


def send_confirmation_email(guest_name: str, guest_email: str, date: str, start_time: str, end_time: str, table_label: str):
    html = _build_confirmation_html(guest_name, date, start_time, end_time, table_label)
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(_send_email(guest_email, "Reservation Confirmed", html))
    except RuntimeError:
        asyncio.run(_send_email(guest_email, "Reservation Confirmed", html))


def send_cancellation_email(guest_name: str, guest_email: str, date: str, table_label: str):
    html = _build_cancellation_html(guest_name, date, table_label)
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(_send_email(guest_email, "Reservation Cancelled", html))
    except RuntimeError:
        asyncio.run(_send_email(guest_email, "Reservation Cancelled", html))
