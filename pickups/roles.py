from functools import wraps

from django.core.exceptions import PermissionDenied

COLLECTOR_GROUP = 'Collector'


def is_collector(user):
    """Return True when the user is authenticated and in the Collector group."""
    return user.is_authenticated and user.groups.filter(name=COLLECTOR_GROUP).exists()


def collector_required(view_func):
    """Require an already-authenticated user to belong to the Collector group."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not is_collector(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return _wrapped


def add_to_group(user, group_name):
    """Add the user to the named group, creating the group if it does not exist."""
    from django.contrib.auth.models import Group

    group, _ = Group.objects.get_or_create(name=group_name)
    user.groups.add(group)
