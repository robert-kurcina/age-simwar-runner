"""Compatibility alias; implementation is in narrative.runtime.dxd_audit."""
import sys
from narrative.runtime import dxd_audit as _implementation

sys.modules[__name__] = _implementation
