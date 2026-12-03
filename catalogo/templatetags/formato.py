from django import template

register = template.Library()


@register.filter
def clp(valor):
    """5000 -> $5.000"""
    try:
        return "$" + f"{int(valor):,}".replace(",", ".")
    except (TypeError, ValueError):
        return valor
