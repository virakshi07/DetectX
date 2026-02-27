def compute_priority(severity, confidence):
    if severity is None or confidence is None:
        return 0
    return round(severity * confidence, 3)