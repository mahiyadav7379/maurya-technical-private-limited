import base64
import io
import json
import logging
import os
import re
import secrets
import time
import urllib.parse
import urllib.request

from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.mail import send_mail
from django.core.validators import validate_email

security_logger = logging.getLogger('core.security')

RECAPTCHA_TEST_SITE_KEY = '6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI'
RECAPTCHA_TEST_SECRET_KEY = '6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe'

DISPOSABLE_OR_DUMMY_EMAIL_DOMAINS = {
    'example.com', 'example.org', 'example.net', 'test.com', 'dummy.com',
    'invalid.com', 'localhost', 'mailinator.com', 'tempmail.com',
    '10minutemail.com', 'guerrillamail.com', 'yopmail.com', 'trashmail.com',
    'fakeinbox.com', 'throwawaymail.com', 'getnada.com', 'dispostable.com',
    'sharklasers.com', 'maildrop.cc', 'abc.com', 'xyz.com', 'fake.com',
}

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png'}
ALLOWED_IMAGE_MIME_TYPES = {'image/jpeg', 'image/jpg', 'image/png'}


def get_client_ip(request):
    """Extract client IP safely from request headers or REMOTE_ADDR."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR') or '0.0.0.0'


def is_recaptcha_test_mode():
    """Return True if Google reCAPTCHA is still using Google's public test keys."""
    site_key = getattr(settings, 'RECAPTCHA_SITE_KEY', RECAPTCHA_TEST_SITE_KEY)
    secret_key = getattr(settings, 'RECAPTCHA_SECRET_KEY', RECAPTCHA_TEST_SECRET_KEY)
    return site_key == RECAPTCHA_TEST_SITE_KEY or secret_key == RECAPTCHA_TEST_SECRET_KEY


def verify_recaptcha(request):
    """
    Verify Google reCAPTCHA v2 token ('g-recaptcha-response') via Google siteverify.
    Never silently succeeds when response token is missing or in production without valid verification.
    """
    recaptcha_response = (request.POST.get('g-recaptcha-response') or '').strip()
    secret_key = getattr(settings, 'RECAPTCHA_SECRET_KEY', '').strip()
    client_ip = get_client_ip(request)

    if not recaptcha_response:
        security_logger.warning("reCAPTCHA failed: missing response token from IP=%s", client_ip)
        return False

    if not secret_key:
        security_logger.error("reCAPTCHA failed: RECAPTCHA_SECRET_KEY is not configured.")
        return False

    try:
        url = 'https://www.google.com/recaptcha/api/siteverify'
        values = {
            'secret': secret_key,
            'response': recaptcha_response,
            'remoteip': client_ip,
        }
        data = urllib.parse.urlencode(values).encode('utf-8')
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=5) as response:
            result = json.loads(response.read().decode('utf-8'))

        if result.get('success'):
            return True

        security_logger.warning(
            "reCAPTCHA rejected by Google for IP=%s errors=%s",
            client_ip,
            result.get('error-codes'),
        )
        return False
    except Exception as exc:
        # Allow offline local dev ONLY when DEBUG=True and Google's public test key is used
        if getattr(settings, 'DEBUG', False) and secret_key == RECAPTCHA_TEST_SECRET_KEY:
            security_logger.warning(
                "reCAPTCHA offline fallback used in DEBUG mode for IP=%s (%s)",
                client_ip,
                exc,
            )
            return True
        security_logger.error("reCAPTCHA verification error for IP=%s: %s", client_ip, exc)
        return False


def validate_indian_phone(phone_str):
    """
    Validates Indian 10-digit mobile number.
    Rejects dummy, fake, repetitive, or invalid numbers.
    Returns (is_valid: bool, result: str)
    """
    if not phone_str or not str(phone_str).strip():
        return False, "Mobile number is required."

    digits = re.sub(r'\D', '', str(phone_str))

    if len(digits) == 12 and digits.startswith('91'):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith('0'):
        digits = digits[1:]

    if len(digits) != 10:
        return False, "Please enter a valid 10-digit mobile number."

    if digits[0] not in ('6', '7', '8', '9'):
        return False, "Mobile number must start with 6, 7, 8, or 9."

    unique_digits = set(digits)
    if len(unique_digits) == 1:
        return False, "Dummy phone number (e.g. 9999999999) is not allowed."

    dummy_sequences = {
        '1234567890', '0123456789', '9876543210', '0987654321',
        '2345678901', '3456789012', '4567890123', '9012345678',
    }
    if digits in dummy_sequences:
        return False, "Dummy sequence phone number is not allowed."

    for ch in unique_digits:
        if digits.count(ch) >= 7:
            return False, "Dummy phone number detected. Please enter a valid mobile number."

    if digits[:2] * 5 == digits or (digits[:3] * 3 + digits[0]) == digits:
        return False, "Repetitive dummy phone pattern is not allowed."

    return True, digits


def validate_strict_email(email_str):
    """
    Validate email address format, domain structure, and reject disposable/dummy domains.
    Returns (is_valid: bool, cleaned_or_error: str)
    """
    email = (email_str or '').strip().lower()
    if not email:
        return False, "Email address is required."
    if len(email) > 150 or ' ' in email:
        return False, "Please enter a valid email address."

    try:
        validate_email(email)
    except ValidationError:
        return False, "Please enter a valid email address."

    local_part, _, domain = email.partition('@')
    if not local_part or not domain or '.' not in domain:
        return False, "Please enter a valid email address."
    if '..' in local_part or '..' in domain:
        return False, "Please enter a valid email address."

    tld = domain.rsplit('.', 1)[-1]
    if len(tld) < 2 or not tld.isalpha():
        return False, "Please enter a valid email domain."

    if domain in DISPOSABLE_OR_DUMMY_EMAIL_DOMAINS:
        return False, "Disposable or dummy email domains are not allowed. Please use your real email address."

    if local_part in {'test', 'dummy', 'fake', 'asdf', 'qwerty', 'admin123', 'none', 'null'}:
        return False, "Please enter your real personal email address."

    return True, email


def validate_uploaded_image(uploaded_file, max_size_mb=None):
    """
    Strictly validate an uploaded profile image:
    - Extension (.jpg, .jpeg, .png)
    - MIME content type (image/jpeg, image/png)
    - Size (default 2 MB)
    - Actual image decoding & re-encoding via Pillow to strip embedded payloads
    Returns (is_valid: bool, clean_content_file_or_error, safe_filename)
    """
    if max_size_mb is None:
        max_size_mb = getattr(settings, 'MAX_PROFILE_PHOTO_SIZE_MB', 2)

    if not uploaded_file:
        return False, "No image file provided.", ""

    raw_name = os.path.basename(getattr(uploaded_file, 'name', '') or '')
    _, ext = os.path.splitext(raw_name.lower())
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        return False, "Only JPG, JPEG, and PNG image files are allowed.", ""

    content_type = (getattr(uploaded_file, 'content_type', '') or '').lower().split(';')[0].strip()
    if content_type and content_type not in ALLOWED_IMAGE_MIME_TYPES:
        return False, "Invalid image MIME type. Please upload a JPG or PNG image.", ""

    max_bytes = max_size_mb * 1024 * 1024
    file_size = getattr(uploaded_file, 'size', 0) or 0
    if file_size <= 0:
        return False, "Uploaded image file is empty.", ""
    if file_size > max_bytes:
        return False, f"Image size must not exceed {max_size_mb} MB.", ""

    try:
        from PIL import Image, UnidentifiedImageError

        uploaded_file.seek(0)
        raw_bytes = uploaded_file.read()
        if len(raw_bytes) > max_bytes:
            return False, f"Image size must not exceed {max_size_mb} MB.", ""

        with Image.open(io.BytesIO(raw_bytes)) as img:
            img.verify()

        with Image.open(io.BytesIO(raw_bytes)) as img:
            img_format = (img.format or '').upper()
            if img_format not in ('JPEG', 'PNG'):
                return False, "Invalid image content. Only real JPG and PNG images are allowed.", ""
            width, height = img.size
            if width < 20 or height < 20 or width > 6000 or height > 6000:
                return False, "Image dimensions must be between 20x20 and 6000x6000 pixels.", ""

            # Re-encode to strip metadata/polyglot trailing bytes
            out_buffer = io.BytesIO()
            if img_format == 'JPEG':
                if img.mode not in ('RGB', 'L'):
                    img = img.convert('RGB')
                img.save(out_buffer, format='JPEG', quality=90, optimize=True)
                out_ext = '.jpg'
            else:
                if img.mode not in ('RGBA', 'RGB', 'L', 'P'):
                    img = img.convert('RGBA')
                img.save(out_buffer, format='PNG', optimize=True)
                out_ext = '.png'

        stem = re.sub(r'[^A-Za-z0-9_-]', '_', os.path.splitext(raw_name)[0])[:40] or 'photo'
        safe_filename = f"{stem}{out_ext}"
        clean_file = ContentFile(out_buffer.getvalue(), name=safe_filename)
        return True, clean_file, safe_filename
    except UnidentifiedImageError:
        return False, "Uploaded file is not a valid JPG or PNG image.", ""
    except Exception:
        return False, "Unable to process image file. Please upload a valid JPG or PNG photo.", ""


def generate_otp(length=6):
    """Generate a cryptographically secure numeric OTP."""
    return ''.join(str(secrets.randbelow(10)) for _ in range(length))


def check_rate_limit(key, max_requests, window_seconds):
    """
    Fixed-window rate limiter backed by Django cache.
    Returns (allowed: bool, retry_after_seconds: int)
    """
    now = int(time.time())
    bucket_key = f"rl:{key}"
    record = cache.get(bucket_key)
    if not record or record.get('reset_at', 0) <= now:
        cache.set(bucket_key, {'count': 1, 'reset_at': now + window_seconds}, timeout=window_seconds)
        return True, 0

    count = record.get('count', 0) + 1
    reset_at = record['reset_at']
    if count > max_requests:
        return False, max(1, reset_at - now)

    cache.set(bucket_key, {'count': count, 'reset_at': reset_at}, timeout=max(1, reset_at - now))
    return True, 0


def is_email_provider_configured():
    """
    Determine whether a real email delivery backend is configured.
    Returns (is_configured: bool, mode: str, missing_message: str)
    """
    backend = getattr(settings, 'EMAIL_BACKEND', '')
    host_user = (getattr(settings, 'EMAIL_HOST_USER', '') or '').strip()
    host_pass = (getattr(settings, 'EMAIL_HOST_PASSWORD', '') or '').strip()

    if 'locmem' in backend:
        return True, 'test', ''

    if 'smtp' in backend and host_user and host_pass and host_pass != 'your_16_digit_app_password_here':
        return True, 'smtp', ''

    if 'console' in backend or 'dummy' in backend or not host_pass:
        return (
            False,
            'console',
            'Email SMTP provider is not configured (set EMAIL_HOST_USER and EMAIL_HOST_PASSWORD in environment variables).',
        )

    return True, 'custom', ''


def send_email_otp(email, otp_code, purpose='registration', recipient_name=''):
    """
    Send OTP email cleanly.
    In DEBUG mode with console backend, writes to server console (never returned in HTTP responses)
    and flags delivery mode='console' so UI/logs clearly indicate setup status.
    In production (DEBUG=False) without configured email provider, refuses to fake sending.
    Returns (sent: bool, mode: str, message: str)
    """
    configured, mode, missing_msg = is_email_provider_configured()
    expiry_mins = max(1, getattr(settings, 'OTP_EXPIRY_SECONDS', 300) // 60)

    if not configured and not getattr(settings, 'DEBUG', False):
        security_logger.error("Email OTP blocked in production: %s", missing_msg)
        return False, mode, missing_msg

    greeting = f"Dear {recipient_name}," if recipient_name else "Dear Student,"
    purpose_title = (
        "Student Registration Verification"
        if purpose == 'registration'
        else "Portal Password Reset Verification"
    )
    subject = f"Maurya Technical - {purpose_title} OTP"
    body = (
        f"{greeting}\n\n"
        f"Your One-Time Password (OTP) for {purpose_title} at Maurya Technical Private Limited is:\n\n"
        f"  OTP CODE: {otp_code}\n\n"
        f"This OTP is valid for {expiry_mins} minutes and can only be used once. "
        f"Do not share this code with anyone.\n\n"
        f"If you did not request this verification, please ignore this email.\n\n"
        f"Regards,\n"
        f"Maurya Technical Private Limited\n"
        f"Alambagh, Lucknow | director@mauryatechnical.in\n"
    )
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'Maurya Technical <director@mauryatechnical.in>')

    try:
        send_mail(subject, body, from_email, [email], fail_silently=False)
        if not configured:
            security_logger.warning("Email OTP written to console backend (SMTP not configured) for %s", email)
        return True, mode, (
            "OTP sent to your email address."
            if configured
            else "Development email console mode active (SMTP credentials not configured in .env)."
        )
    except Exception as exc:
        security_logger.error("Failed sending email OTP to %s: %s", email, exc)
        return False, mode, "Unable to send verification email at the moment. Please verify SMTP configuration or try again later."


def is_sms_gateway_configured():
    """
    Check whether an SMS gateway provider is configured via environment variables.
    Returns (configured: bool, provider: str)
    """
    provider = (getattr(settings, 'SMS_PROVIDER', '') or '').strip().lower()
    if provider in ('fast2sms', 'msg91'):
        api_key = (getattr(settings, 'SMS_API_KEY', '') or '').strip()
        return bool(api_key), provider
    if provider == 'twilio':
        sid = (getattr(settings, 'TWILIO_ACCOUNT_SID', '') or '').strip()
        token = (getattr(settings, 'TWILIO_AUTH_TOKEN', '') or '').strip()
        from_num = (getattr(settings, 'TWILIO_FROM_NUMBER', '') or '').strip()
        return bool(sid and token and from_num), provider
    return False, ''


def send_sms_otp(phone, otp_code):
    """
    Send 6-digit OTP via configured SMS gateway (Fast2SMS, MSG91, or Twilio).
    Never pretends SMS sending works when no gateway is configured.
    Returns (sent: bool, message: str)
    """
    configured, provider = is_sms_gateway_configured()
    if not configured:
        return (
            False,
            "SMS gateway is not configured. Set SMS_PROVIDER and SMS_API_KEY (or Twilio credentials) in environment variables.",
        )

    expiry_mins = max(1, getattr(settings, 'OTP_EXPIRY_SECONDS', 300) // 60)
    sms_text = (
        f"Your Maurya Technical verification OTP is {otp_code}. "
        f"Valid for {expiry_mins} minutes. Do not share with anyone."
    )

    try:
        if provider == 'fast2sms':
            payload = urllib.parse.urlencode({
                'route': 'otp',
                'variables_values': otp_code,
                'numbers': phone,
            }).encode('utf-8')
            req = urllib.request.Request(
                'https://www.fast2sms.com/dev/bulkV2',
                data=payload,
                headers={
                    'authorization': settings.SMS_API_KEY,
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                if data.get('return'):
                    return True, f"OTP sent to +91 {phone}."
                return False, data.get('message', 'SMS gateway rejected request.')

        if provider == 'msg91':
            payload = json.dumps({
                'mobiles': f'91{phone}',
                'OTP': otp_code,
                'sender': getattr(settings, 'SMS_SENDER_ID', 'MAURYA'),
            }).encode('utf-8')
            req = urllib.request.Request(
                'https://control.msg91.com/api/v5/otp',
                data=payload,
                headers={
                    'authkey': settings.SMS_API_KEY,
                    'Content-Type': 'application/json',
                },
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                if data.get('type') == 'success':
                    return True, f"OTP sent to +91 {phone}."
                return False, data.get('message', 'MSG91 rejected request.')

        if provider == 'twilio':
            sid = settings.TWILIO_ACCOUNT_SID
            token = settings.TWILIO_AUTH_TOKEN
            from_num = settings.TWILIO_FROM_NUMBER
            auth_header = base64.b64encode(f"{sid}:{token}".encode('utf-8')).decode('ascii')
            payload = urllib.parse.urlencode({
                'To': f'+91{phone}',
                'From': from_num,
                'Body': sms_text,
            }).encode('utf-8')
            req = urllib.request.Request(
                f'https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json',
                data=payload,
                headers={
                    'Authorization': f'Basic {auth_header}',
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                if 200 <= resp.status < 300:
                    return True, f"OTP sent to +91 {phone}."
                return False, "Twilio SMS delivery failed."
    except Exception as exc:
        security_logger.error("SMS OTP send error via %s for %s: %s", provider, phone, exc)
        return False, "SMS gateway request failed. Please try again shortly."

    return False, "Unsupported SMS provider configured."
