def success(data, message="success"):
    return {
        "status": "success",
        "message": message,
        "data": data,
    }


def error(message="error"):
    return {
        "status": "error",
        "message": message,
        "data": None,
    }
