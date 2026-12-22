from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler


class RevisionConflictError(APIException):
    status_code = 409
    default_detail = "Session state has changed; reload snapshot."
    default_code = "REVISION_CONFLICT"


class DomainRuleError(APIException):
    status_code = 400
    default_detail = "Operation violates domain rules."
    default_code = "DOMAIN_RULE_ERROR"


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    code = getattr(exc, "default_code", "API_ERROR")
    if isinstance(code, str):
        code = code.upper()
    else:
        code = "API_ERROR"

    message = "Request failed."
    details = response.data
    if isinstance(response.data, dict) and "detail" in response.data:
        message = str(response.data["detail"])
        details = {k: v for k, v in response.data.items() if k != "detail"}
    elif isinstance(response.data, list) and response.data:
        message = str(response.data[0])

    response.data = {
        "error": {
            "code": code,
            "message": message,
            "details": details,
        }
    }
    return response
