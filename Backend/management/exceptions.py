import logging

from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def api_exception_handler(exc, context):
    """DRF handler that adds a flat ``message`` field clients can show directly.

    DRF returns field errors as ``{"field": ["msg", ...]}``. The mobile app only
    needs one readable sentence, so we add ``message`` alongside the details.
    """
    response = exception_handler(exc, context)
    if response is None:
        return None

    data = response.data
    message = None
    if isinstance(data, dict):
        if "detail" in data:
            message = str(data["detail"])
        else:
            for field, errors in data.items():
                first = errors[0] if isinstance(errors, list) and errors else errors
                prefix = "" if field in ("non_field_errors", "image") else f"{field.replace('_', ' ').capitalize()}: "
                message = f"{prefix}{first}"
                break
        data.setdefault("message", message)
    elif isinstance(data, list) and data:
        response.data = {"detail": data, "message": str(data[0])}
    return response
