"""
Monkey patch для исправления проблемы с копированием контекста в Django 4.2.7 и Python 3.14
"""
import copy
from django.template import context

# Сохраняем оригинальный метод __copy__
original_copy = context.Context.__copy__

def patched_copy(self):
    """Исправленный метод копирования контекста"""
    duplicate = super(context.Context, self).__copy__()
    if hasattr(self, 'dicts'):
        duplicate.dicts = self.dicts[:]
    else:
        duplicate.dicts = []
    duplicate._cached_relations = {}
    return duplicate

# Применяем патч
context.Context.__copy__ = patched_copy
