"""Compatibility alias; implementation is in narrative.runtime.epistemic."""
import sys
from narrative.runtime import epistemic as _implementation

sys.modules[__name__] = _implementation
