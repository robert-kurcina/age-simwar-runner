"""Compatibility alias; implementation is in narrative.runtime.epistemic_shock."""
import sys
from narrative.runtime import epistemic_shock as _implementation

sys.modules[__name__] = _implementation
