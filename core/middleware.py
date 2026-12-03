class PerformanceAndSecurityMiddleware:
    """
    Adds static/media browser caching headers and safe HTTP security headers
    without altering HTML responses or third-party embed behavior.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        path = request.path
        if path.startswith('/static/'):
            if 'Cache-Control' not in response or 'max-age=0' in response.get('Cache-Control', ''):
                response['Cache-Control'] = 'public, max-age=31536000, immutable'
        elif path.startswith('/media/'):
            if 'Cache-Control' not in response:
                response['Cache-Control'] = 'public, max-age=2592000'

        response.setdefault('X-Content-Type-Options', 'nosniff')
        response.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        response.setdefault('Permissions-Policy', 'geolocation=(), microphone=(), camera=()')

        return response
