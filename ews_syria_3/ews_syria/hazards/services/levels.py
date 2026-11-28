"""Turns an indicator value into an alert level (1 Normal .. 4 Emergency)."""


def classify(value, direction, thresholds):
    watch, warning, emergency = thresholds
    if direction == "high":
        if value >= emergency:
            return 4
        if value >= warning:
            return 3
        if value >= watch:
            return 2
        return 1
    if value <= emergency:
        return 4
    if value <= warning:
        return 3
    if value <= watch:
        return 2
    return 1
