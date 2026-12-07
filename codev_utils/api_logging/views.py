from django.core.handlers.wsgi import WSGIRequest
from django.views.decorators.csrf import csrf_exempt

from bca.apps.logging.context import log_call
from django.db import transaction

from lib.renderers import IndentedJSONRenderer


class LoggedView(object):
    log_api_call = True
    log_request_data = True
    log_response_data = True

    def __init__(self, *args, **kwargs):
        super(LoggedView, self).__init__(*args, **kwargs)

        self.log = None

    @property
    def log_source(self):
        raise NotImplemented('LoggedView subclass needs to define self.log_source')

    @property
    def log_destination(self):
        raise NotImplemented('LoggedView subclass needs to define self.log_destination')

    @property
    def log_call_type(self):
        raise NotImplemented('LoggedView subclass needs to define self.log_call_type')

    def log_config(self, request):
        registration_number = getattr(self, 'kwargs', {}).get(
            'registration_number', None
        )

        return {
            'source': self.log_source,
            'destination': self.log_destination,
            'call_type': self.log_call_type,
            'url': request.path,
            'method': request.method,
            'body': self.log_request(request),
            'vehicle': None,
            'registration_number': registration_number,
            'external_id': None,
            'request': request,
        }

    def log_request(self, request):
        if not self.log_request_data:
            return ''

        if hasattr(request, 'data'):
            return request.data.decode('utf-8')

        if hasattr(request, 'DATA'):
            return request.DATA.decode('utf-8')

        if request.method == 'POST':
            if request.POST:
                return request.POST

        if isinstance(request, WSGIRequest) or request.method == 'POST':
            body = self.get_body(request)
            if body:
                return body.decode('utf-8')

        return ''

    def log_response(self, response):
        if not self.log_response_data:
            return ''

        if hasattr(response, 'render'):
            response.render()

        if hasattr(response, 'content'):
            return response.content.decode('utf-8')

        return ''

    @csrf_exempt
    def dispatch(self, request, *args, **kwargs):
        if not self.log_api_call:
            return super(LoggedView, self).dispatch(request, *args, **kwargs)

        with log_call(**self.log_config(request)) as log:
            self.log = log

            with transaction.atomic():
                response = super(LoggedView, self).dispatch(request, *args, **kwargs)

            if self.log_response_data:
                response.accepted_renderer = IndentedJSONRenderer()
                response.accepted_media_type = "application/json"
                response.renderer_context = {"dummy": "needed_to_fake_renderer"}
                self.log.response = self.log_response(response)

            self.log.status_code = response.status_code

            return response

    @staticmethod
    def get_body(request):
        try:
            return getattr(request, 'body', None)
        except Exception:
            # General exception is raised from django.http.request.body()
            # when a filestream is present in request.body
            pass
