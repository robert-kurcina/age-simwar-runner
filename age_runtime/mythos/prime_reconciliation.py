"""Compatibility alias; implementation is in narrative.runtime.prime_reconciliation."""
import sys
from narrative.runtime import prime_reconciliation as _implementation

sys.modules[__name__] = _implementation
