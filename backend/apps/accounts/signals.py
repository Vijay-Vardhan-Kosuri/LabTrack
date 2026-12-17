"""
LabTrack Accounts Signals
"""

import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User

logger = logging.getLogger("apps.accounts")


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Log user creation for audit purposes."""
    if created:
        logger.info("New user account created: %s (ID: %s)", instance.email, instance.id)
