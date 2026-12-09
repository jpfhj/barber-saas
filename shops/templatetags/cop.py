from django import template

register = template.Library()


@register.filter
def cop(value):
    """Formatea un entero como pesos colombianos: 15000 -> $15.000"""
    try:
        return "$" + f"{int(value):,}".replace(",", ".")
    except (TypeError, ValueError):
        return value
