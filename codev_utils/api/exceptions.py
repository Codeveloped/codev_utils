
class APIError(RuntimeError):
    error_code = 'api_error'
    error_message = "An API error occurred"
    status_code = 500
    log_error = True

    def __str__(self):
        return '{}: {}'.format(self.__class__.__name__, self.error_message)


class APIForbiddenError(APIError):
    error_code = 'api_forbidden_error'
    error_message = "Incorrect authentication credentials."
    status_code = 403
    log_error = True


class InternalServerError(APIError):
    def __init__(self, exc):
        self.error_code = 'internal_server_error'
        self.error_message = "An internal server error occurred"


class DataSupplierError(APIError):
    """ Error which is raise when data supplier is unavailable """
    status_code = 503
    error_code = 'data_supplier_unavailable'
    error_message = (
        'Due to technical issues at one of our data suppliers,'
        ' this service is not available at the moment'
    )


class AuthenticationError(APIError):
    log_error = False


class AuthHeaderMissing(AuthenticationError):
    error_code = 'authorization_header_missing'
    error_message = "Authorization header is expected"
    status_code = 401


class BearerMissing(AuthenticationError):
    error_code = 'invalid_header'
    error_message = "Authorization header must start with 'Bearer '"
    status_code = 401


class InvalidHeaderStructure(AuthenticationError):
    error_code = 'invalid_header'
    error_message = "Authorization header must be 'Bearer token'"
    status_code = 401


class InvalidToken(AuthenticationError):
    error_code = 'invalid_token'
    error_message = "Not a well formatted token"
    status_code = 401


class SubscriberNotFound(AuthenticationError):
    error_code = 'invalid_subscriber'
    error_message = "No subscriber found"
    status_code = 403


class SubscriptionNotFound(AuthenticationError):
    error_code = 'invalid_subscription'
    error_message = "No subscription for this API version"
    status_code = 403
