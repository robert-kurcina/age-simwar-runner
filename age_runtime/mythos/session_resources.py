"""Compatibility alias; implementation is in narrative.runtime.session_resources."""
import sys
from narrative.runtime import session_resources as _implementation

sys.modules[__name__] = _implementation
