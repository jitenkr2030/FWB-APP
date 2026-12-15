"""Small template filters shared across INTIMLY templates."""
from django import template

register = template.Library()


@register.filter
def split(value, sep=","):
    """Split a delimited string into a list of trimmed, non-empty parts."""
    return [t.strip() for t in (str(value) if value else "").split(sep) if t.strip()]


@register.filter
def strip(value):
    return (str(value) if value else "").strip()
