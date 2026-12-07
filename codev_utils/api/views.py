from .response_handlers import exception_handler
from apps.auth.api_1_1.mixin import SubscriptionPermission, ApiAccessMixin, \
    InactiveUserTokenAuthentication
from ..api_logging.views import LoggedView
from .json_response import IndentedJSONResponse




class BaseAPIView(LoggedView):
    def handle_exception(self, exc):
        return exception_handler(exc)

    def success(self, data, status_code=200):
        data['status'] = 'success'
        data['errors'] = []

        return IndentedJSONResponse(data, status=status_code)

    def error(self, errors, status_code):
        if not isinstance(errors, list):
            errors = [errors]

        message = {
            'status': 'error',
            'errors': errors
        }
        return IndentedJSONResponse(message, status=status_code)


class SubscriptionAPIView(SubscriptionPermission, BaseAPIView):
    authentication_classes = []


class SubscriptionUserAPIView(ApiAccessMixin, BaseAPIView):
    pass


class SubscriptionInactiveUserAPIView(InactiveUserTokenAuthentication, BaseAPIView):
    pass
