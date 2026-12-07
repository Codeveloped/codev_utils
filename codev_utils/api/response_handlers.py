import logging

from . import exceptions
from .json_response import IndentedJSONResponse

logger = logging.getLogger(__name__)


def exception_handler(original_exc, context=None):
    if not isinstance(original_exc, exceptions.APIError):
        exc = exceptions.InternalServerError(original_exc)
    else:
        exc = original_exc

    if exc.log_error:
        logger.exception(exc)

    return IndentedJSONResponse(
        {
            'status': 'error',
            'errors': [
                {
                    'code': exc.error_code,
                    'message': exc.error_message,
                    'original': str(original_exc.__class__),
                    'str': str(original_exc),
                }
            ]
        },
        status=exc.status_code
    )

