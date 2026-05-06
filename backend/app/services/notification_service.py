from datetime import datetime, timedelta
from typing import List
from sqlalchemy.orm import Session
from app.models.task import Task
from app.utils.logger import logger
from app.config import settings


class NotificationService:
    """Service for managing task notifications."""

    def __init__(self, db: Session):
        self.db = db

    def check_upcoming_tasks(self, minutes_ahead: int = 30) -> List[Task]:
        """
        Find tasks due within the specified time window.

        Args:
            minutes_ahead: Number of minutes to look ahead

        Returns:
            List of tasks due within the window
        """
        try:
            now = datetime.utcnow()
            reminder_window = now + timedelta(minutes=minutes_ahead)

            tasks = (
                self.db.query(Task)
                .filter(
                    Task.status == "pending",
                    Task.due_date >= now,
                    Task.due_date <= reminder_window,
                    Task.deleted_at.is_(None),
                )
                .all()
            )

            logger.info(f"Found {len(tasks)} upcoming tasks")
            return tasks

        except Exception as e:
            logger.error(f"Failed to check upcoming tasks: {e}")
            raise

    def send_browser_notification(self, task: Task):
        """
        Trigger browser notification via API response.
        Frontend will handle actual browser notification display.
        """
        logger.info(f"Browser notification triggered for task: {task.id}")
        return {
            "type": "browser",
            "title": f"Task Due: {task.title}",
            "body": f"Due: {task.due_date.strftime('%Y-%m-%d %H:%M')}"
            if task.due_date
            else "",
            "task_id": task.id,
        }

    def send_email_notification(self, task: Task, recipient_email: str) -> bool:
        """
        Send email reminder for a task.

        Args:
            task: The task to send reminder for
            recipient_email: Email address to send to

        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            if not all(
                [
                    settings.SMTP_SERVER,
                    settings.SMTP_USERNAME,
                    settings.SMTP_PASSWORD,
                ]
            ):
                logger.warning("Email configuration missing, skipping email notification")
                return False

            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart

            msg = MIMEMultipart()
            msg["From"] = settings.EMAIL_FROM or settings.SMTP_USERNAME
            msg["To"] = recipient_email
            msg["Subject"] = f"Task Reminder: {task.title}"

            body = f"""
            <html>
            <body>
                <h2>Task Reminder</h2>
                <p><strong>Task:</strong> {task.title}</p>
                <p><strong>Due:</strong> {task.due_date.strftime('%Y-%m-%d %H:%M') if task.due_date else 'Not set'}</p>
                <p><strong>Description:</strong> {task.description or 'No description'}</p>
                <p><strong>Priority:</strong> {'High' if task.is_urgent and task.is_important else 'Medium' if task.is_urgent or task.is_important else 'Low'}</p>
            </body>
            </html>
            """
            msg.attach(MIMEText(body, "html"))

            server = smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT)
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.sendmail(msg["From"], recipient_email, msg.as_string())
            server.quit()

            logger.info(f"Email notification sent for task: {task.id}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")
            return False

    def get_today_todos(self) -> List[Task]:
        """Get tasks due today."""
        try:
            today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            today_end = today_start + timedelta(days=1)

            todos = (
                self.db.query(Task)
                .filter(
                    Task.status == "pending",
                    Task.due_date >= today_start,
                    Task.due_date < today_end,
                    Task.deleted_at.is_(None),
                )
                .order_by(Task.priority.desc(), Task.due_date.asc())
                .all()
            )

            return todos

        except Exception as e:
            logger.error(f"Failed to get today's todos: {e}")
            raise
