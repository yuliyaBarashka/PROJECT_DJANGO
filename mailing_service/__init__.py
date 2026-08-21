# Исправление для совместимости с Python 3.14
try:
    from . import monkey_patch
except ImportError:
    pass
