from django import template
from django.utils.timesince import timesince

register = template.Library()

@register.filter
def time_ago(value):
    try:
        return timesince(value) + ' ago'
    except Exception:
        return ''
