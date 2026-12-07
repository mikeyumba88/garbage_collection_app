from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile_for_new_user(sender, instance, created, **kwargs):
    """Give every new user a profile row, including admin-created accounts."""
    if created and not kwargs.get('raw', False):
        Profile.objects.get_or_create(user=instance)
