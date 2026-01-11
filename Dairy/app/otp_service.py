from django.core.mail import send_mail
from django.conf import settings
import random


def generate_otp() -> str:
    """Return a zero-padded 6-digit OTP string."""
    return f"{random.randint(0, 999999):06d}"


def send_otp_email(to_email: str, otp: str | None = None, *, subject: str = "Your verification code", from_email: str | None = None) -> str:
    if otp is None:
        otp = generate_otp()

    message = f"Your verification code is: {otp}"
    if from_email is None:
        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com')

    # send_mail will use EMAIL_BACKEND configured in settings
    send_mail(subject, message, from_email, [to_email], fail_silently=False)
    return otp
