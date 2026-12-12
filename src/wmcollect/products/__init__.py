"""Local analogues of the 88 WorldMonitor operations the fetch path does not implement.

Invoke ``python -m wmcollect products``. Do not import this package from the
fetch runner. The AI client lives here and is not used by snapshot collection.
"""

from wmcollect.products.run import run_products

__all__ = ["run_products"]
