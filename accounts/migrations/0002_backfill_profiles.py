from django.conf import settings
from django.db import migrations


def create_missing_profiles(apps, schema_editor):
    """Give accounts that existed before Profile was added a profile row."""
    User = apps.get_model(*settings.AUTH_USER_MODEL.split('.'))
    Profile = apps.get_model('accounts', 'Profile')
    existing_user_ids = Profile.objects.values_list('user_id', flat=True)
    Profile.objects.bulk_create(
        [
            Profile(user_id=user_id)
            for user_id in User.objects.exclude(id__in=existing_user_ids)
            .values_list('id', flat=True)
        ]
    )


def delete_profiles(apps, schema_editor):
    apps.get_model('accounts', 'Profile').objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_missing_profiles, delete_profiles),
    ]
