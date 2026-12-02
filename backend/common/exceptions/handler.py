from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    """Return every error in the same envelope as success_response."""
    response = exception_handler(exc, context)

    if response is None:
        return None

    data = response.data
    if isinstance(data, dict) and "detail" in data and len(data) == 1:
        message, errors = str(data["detail"]), None
    elif isinstance(data, list):
        message, errors = "Validation error", data
    else:
        message, errors = "Validation error", data

    response.data = {"success": False, "message": message, "errors": errors}
    return response
