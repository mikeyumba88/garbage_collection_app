from .roles import is_collector


def user_roles(request):
    return {
        'is_collector': request.user.is_authenticated and is_collector(request.user),
    }