"""
LabTrack Notifications Celery Tasks
Handles asynchronous delivery of notifications via email and in-app channels.
"""
import logging
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

from config.celery import app as celery_app

logger = logging.getLogger("apps.notifications")


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_email_verification_task(self, user_id):
    """
    Generate (or fetch) an EmailVerificationToken and send a verification email.
    """
    try:
        from apps.accounts.models import User, EmailVerificationToken
        import secrets

        user = User.objects.get(id=user_id)
        expires_at = timezone.now() + timezone.timedelta(hours=24)

        token_obj, _ = EmailVerificationToken.objects.update_or_create(
            user=user,
            defaults={
                "token": secrets.token_urlsafe(48),
                "expires_at": expires_at,
                "verified_at": None,
            },
        )

        verification_url = (
            f"{getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')}"
            f"/verify-email?token={token_obj.token}"
        )

        send_mail(
            subject="Verify your LabTrack email address",
            message=(
                f"Hello {user.first_name},\n\n"
                f"Please verify your email by visiting:\n{verification_url}\n\n"
                "This link expires in 24 hours."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        logger.info("Email verification sent to %s", user.email)

    except Exception as exc:
        logger.exception("send_email_verification_task failed for user_id=%s", user_id)
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_password_reset_task(self, user_id, token):
    """Send a password reset email."""
    try:
        from apps.accounts.models import User

        user = User.objects.get(id=user_id)
        reset_url = (
            f"{getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')}"
            f"/reset-password?token={token}"
        )

        send_mail(
            subject="Reset your LabTrack password",
            message=(
                f"Hello {user.first_name},\n\n"
                f"Click the link below to reset your password:\n{reset_url}\n\n"
                "This link expires in 1 hour. If you did not request this, ignore this email."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        logger.info("Password reset email sent to %s", user.email)

    except Exception as exc:
        logger.exception("send_password_reset_task failed for user_id=%s", user_id)
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_notification_task(self, notification_id):
    """
    Process a Notification: send in-app delivery record and email notification.
    """
    try:
        from apps.notifications.models import Notification, NotificationDelivery

        notification = Notification.objects.select_related("recipient").get(id=notification_id)
        user = notification.recipient

        # --- In-app delivery ---
        in_app_delivery = NotificationDelivery.objects.create(
            notification=notification,
            channel=NotificationDelivery.CHANNEL_IN_APP,
            status=NotificationDelivery.STATUS_DELIVERED,
            sent_at=timezone.now(),
            delivered_at=timezone.now(),
        )

        # --- Email delivery ---
        email_delivery = NotificationDelivery.objects.create(
            notification=notification,
            channel=NotificationDelivery.CHANNEL_EMAIL,
            status=NotificationDelivery.STATUS_PENDING,
        )

        try:
            send_mail(
                subject=notification.title,
                message=notification.message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
            email_delivery.status = NotificationDelivery.STATUS_SENT
            email_delivery.sent_at = timezone.now()
            email_delivery.save(update_fields=["status", "sent_at"])
            logger.info("Notification email sent to %s: %s", user.email, notification.title)

        except Exception as email_exc:
            email_delivery.status = NotificationDelivery.STATUS_FAILED
            email_delivery.failed_at = timezone.now()
            email_delivery.error_message = str(email_exc)
            email_delivery.save(update_fields=["status", "failed_at", "error_message"])
            logger.warning("Email delivery failed for notification %s: %s", notification_id, email_exc)

    except Exception as exc:
        logger.exception("send_notification_task failed for notification_id=%s", notification_id)
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_appointment_reminder_task(self, appointment_id):
    """Send a reminder for an upcoming appointment."""
    try:
        from apps.appointments.models import Appointment
        from apps.notifications.models import Notification

        appointment = Appointment.objects.select_related(
            "patient__user", "laboratory"
        ).get(id=appointment_id)

        patient_user = getattr(appointment.patient, "user", None)
        if not patient_user:
            logger.warning(
                "Appointment %s patient has no linked user account; skipping reminder.", appointment_id
            )
            return

        notification = Notification.objects.create(
            recipient=patient_user,
            laboratory=appointment.laboratory,
            notification_type="appointment_reminder",
            title="Appointment Reminder",
            message=(
                f"Dear {appointment.patient.full_name},\n\n"
                f"This is a reminder for your appointment at {appointment.laboratory.name} "
                f"on {appointment.scheduled_date} at {appointment.scheduled_time}."
            ),
            reference_type="Appointment",
            reference_id=str(appointment.id),
        )

        appointment.reminder_sent = True
        appointment.save(update_fields=["reminder_sent"])

        send_notification_task.delay(str(notification.id))
        logger.info("Appointment reminder queued for appointment %s", appointment_id)

    except Exception as exc:
        logger.exception("send_appointment_reminder_task failed for appointment_id=%s", appointment_id)
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_critical_result_alert_task(self, result_id):
    """
    Alert lab staff and the ordering pathologist about a critical test result.
    """
    try:
        from apps.results.models import TestResult
        from apps.notifications.models import Notification

        result = TestResult.objects.select_related(
            "laboratory", "test", "performed_by", "test_order__patient"
        ).get(id=result_id)

        if not result.is_critical:
            return

        # Notify the technician who entered the result
        if result.performed_by:
            notification = Notification.objects.create(
                recipient=result.performed_by,
                laboratory=result.laboratory,
                notification_type="critical_result",
                title="Critical Result Alert",
                message=(
                    f"A critical result has been recorded for test '{result.test.name}' "
                    f"on patient {result.test_order.patient.full_name}. "
                    f"Result value: {result.result_value} {result.unit}. "
                    "Please ensure immediate escalation."
                ),
                reference_type="TestResult",
                reference_id=str(result.id),
            )
            send_notification_task.delay(str(notification.id))

        logger.info("Critical result alert sent for result %s", result_id)

    except Exception as exc:
        logger.exception("send_critical_result_alert_task failed for result_id=%s", result_id)
        raise self.retry(exc=exc)
