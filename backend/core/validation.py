def is_blank(data: str) -> bool:
    """빈 문자열 여부 검증"""
    return data.strip() == ""


def is_defaults(data: str, defaults: str) -> bool:
    """디폴트 값 여부 검증"""
    return data.strip() == defaults.strip()
