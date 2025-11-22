from django import template

register = template.Library()

@register.filter
def price(value):
    try:
        return f"{int(value):,}"
    except:
        return value
