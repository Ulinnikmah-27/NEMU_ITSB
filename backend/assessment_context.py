"""Private persistent schema selected only after authenticating the source teacher."""
from contextvars import ContextVar
_schema=ContextVar('nemu_assessment_schema',default=None)
def current_schema():return _schema.get() or 'nemu'
