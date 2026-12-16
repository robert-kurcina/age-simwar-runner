"""Compatibility alias; implementation is in narrative.runtime.improvisation."""
import sys
from narrative.runtime import improvisation as _implementation

sys.modules[__name__] = _implementation
