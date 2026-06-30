def build_response(question: str, tool_result: dict):

    return {
        "question": question,
        "answer": tool_result,
        "format": "velloe_ai_response",
        "status": "success"
    }