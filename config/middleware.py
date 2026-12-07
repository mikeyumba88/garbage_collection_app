from django.urls import get_script_prefix, set_script_prefix


class ReverseProxyPrefixMiddleware:
    """Apply X-Script-Name from a reverse proxy (e.g. XAMPP Apache) per request."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        previous = get_script_prefix()
        prefix = request.META.get('HTTP_X_SCRIPT_NAME', '').strip()
        if prefix:
            normalized = '/' + prefix.strip('/')
            request.META['SCRIPT_NAME'] = normalized
            if request.path != normalized and not request.path.startswith(normalized + '/'):
                request.path = f"{normalized}{request.path_info}"
            set_script_prefix(normalized + '/')
        else:
            set_script_prefix('/')
        try:
            return self.get_response(request)
        finally:
            set_script_prefix(previous)
