from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Signup details collected from residents.

    Admin/staff accounts are never asked for these, so the fields stay optional
    and every user still gets a profile row via the post_save signal.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile'
    )
    phone_number = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.user.username
