def validate_response(response):
    if len(response["answer"]) < 10:
        return False

    if not response["citations"]:
        return False

    return True