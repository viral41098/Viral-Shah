"""Research screen. Not a forecast, and not a trading recommendation.

Nothing in this package can guarantee a profit. It only ranks names and
refuses to size a position when a required input or a stop is missing.
"""

from screen.pipeline import screen_session

__all__ = ["screen_session"]
