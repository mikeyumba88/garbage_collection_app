from django.db import migrations

COLLECTOR_GROUP = 'Collector'


def create_collector_group(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.get_or_create(name=COLLECTOR_GROUP)


def delete_collector_group(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name=COLLECTOR_GROUP).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('pickups', '0001_initial'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.RunPython(create_collector_group, delete_collector_group),
    ]
