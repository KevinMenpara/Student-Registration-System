"""Create (or reset) demo data so visitors can try the app without registering.

Run on every start: it is idempotent, and it clears the demo student's test so
each visitor can take it from the beginning.

    python manage.py seed_demo
"""
import os
from datetime import date, timedelta

from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from django.utils import timezone

from main.models import Application, ApplicantResponse, Deadline, Notification, Question, Test

DEMO_EMAIL = "student@demo.test"
DEMO_PASSWORD = "DemoStudent2026"

QUESTIONS = [
    ("Which data structure works on a first-in, first-out basis?", ["Stack", "Queue", "Tree", "Graph"], "2"),
    ("What does HTTP status code 404 mean?", ["Server error", "Unauthorized", "Not found", "Redirect"], "3"),
    ("Which SQL clause filters rows after grouping?", ["WHERE", "ORDER BY", "HAVING", "LIMIT"], "3"),
    ("What is the time complexity of binary search?", ["O(n)", "O(log n)", "O(n log n)", "O(1)"], "2"),
    ("Which Git command creates a new branch and switches to it?", ["git branch -d", "git merge", "git switch -c", "git stash"], "3"),
]


def _pdf(title):
    """A one-page placeholder PDF."""
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    buffer = BytesIO()
    page = canvas.Canvas(buffer, pagesize=A4)
    page.setFont("Helvetica-Bold", 18)
    page.drawString(72, 760, title)
    page.setFont("Helvetica", 11)
    page.drawString(72, 736, "Demo document for the Student Registration System demo.")
    page.save()
    return buffer.getvalue()


def _png():
    """A small grey placeholder photo."""
    from PIL import Image

    buffer = BytesIO()
    Image.new("RGB", (240, 300), (200, 204, 212)).save(buffer, format="PNG")
    return buffer.getvalue()


def _ensure(path, make):
    """Save a placeholder file once and return its storage path."""
    if not default_storage.exists(path):
        default_storage.save(path, ContentFile(make()))
    return path


class Command(BaseCommand):
    help = "Create or reset the demo student, test window and sample questions."

    def handle(self, *args, **options):
        now = timezone.now()
        windows = {
            "app_start": now - timedelta(days=30),
            "app_end": now + timedelta(days=365),
            "test_start": now - timedelta(days=1),
            "test_end": now + timedelta(days=365),
        }
        for name, time in windows.items():
            Deadline.objects.update_or_create(name=name, defaults={"time": time})

        for qid, (text, options, answer) in enumerate(QUESTIONS, start=1):
            Question.objects.update_or_create(
                qid=qid,
                defaults={"ques": text, "op1": options[0], "op2": options[1], "op3": options[2], "op4": options[3], "ans": answer},
            )

        student, created = User.objects.get_or_create(username=DEMO_EMAIL, defaults={"email": DEMO_EMAIL, "first_name": "Demo"})
        if created:
            student.set_password(DEMO_PASSWORD)
            student.save()

        app, _ = Application.objects.update_or_create(
            student=student,
            defaults={
                "app_status": "A",
                "name": "Demo Student",
                "gender": "P",
                "dob": date(2005, 1, 1),
                "father": "Demo Parent",
                "mother": "Demo Parent",
                "phone": "9000000000",
                "alt_phone": "9000000001",
                "address": "Demo address",
                "city": "Gandhinagar",
                "state": "Gujarat",
                "country": "India",
                "postal_code": "382007",
                "ssc": "Demo School",
                "ssc_per": "90",
                "hsc": "Demo School",
                "hsc_per": "90",
                "gujcet": "100",
                "jee": "95",
                "id_proof": _ensure("demo/id_proof.pdf", lambda: _pdf("ID proof")),
                "photo": _ensure("demo/photo.png", _png),
                "marks_10": _ensure("demo/marks_10.pdf", lambda: _pdf("Class 10 marksheet")),
                "marks_12": _ensure("demo/marks_12.pdf", lambda: _pdf("Class 12 marksheet")),
                "order_id": "demo_order",
                "payment_id": "demo_payment",
                "payment_receipt": _ensure("demo/payment_receipt.pdf", lambda: _pdf("Payment receipt")),
            },
        )

        Notification.objects.get_or_create(
            filter_flag="S",
            recipient=app,
            content="Welcome! Your application is accepted and the test is open.",
        )

        # Fresh test for every visitor session after a restart.
        ApplicantResponse.objects.filter(app_no=app).delete()
        Test.objects.filter(app_no=app).delete()

        admin_password = os.getenv("DEMO_ADMIN_PASSWORD")
        if admin_password:
            admin, _ = User.objects.get_or_create(username="admin@demo.test", defaults={"email": "admin@demo.test"})
            admin.is_staff = admin.is_superuser = True
            admin.set_password(admin_password)
            admin.save()

        self.stdout.write(self.style.SUCCESS(f"Demo ready: log in as {DEMO_EMAIL} / {DEMO_PASSWORD}"))
