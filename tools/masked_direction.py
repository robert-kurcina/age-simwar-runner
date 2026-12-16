"""Compatibility entry point; implementation is in narrative.scripts.masked_direction."""
import sys

if __name__ == "__main__" and not __package__:
    # Preserve direct execution of the historical script from a checkout.
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from narrative.scripts import masked_direction as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
