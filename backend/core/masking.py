def conceal(sensitive_data: str) -> str:
    """민감 문자열의 원문을 숨기고 글자 수만 반환"""
    return f"{len(sensitive_data.strip())}자"
