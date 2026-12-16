"""Compatibility alias; implementation is in narrative.runtime.gm_facts."""
import sys
from narrative.runtime import gm_facts as _implementation

sys.modules[__name__] = _implementation
