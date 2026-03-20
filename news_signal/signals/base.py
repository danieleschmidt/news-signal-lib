"""Abstract Signal base class."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from ..output.result import SignalResult


class Signal(ABC):
    """
    Abstract base for all trading signals.

    Implementors must define :meth:`score`.

    Example
    -------
    .. code-block:: python

        class MySignal(Signal):
            name = "my_signal"

            def score(self, data: Any) -> SignalResult:
                ...
    """

    #: Override in subclasses — used for display and serialization.
    name: str = "unnamed_signal"

    @abstractmethod
    def score(self, data: Any) -> SignalResult:
        """
        Compute a signal from *data*.

        Parameters
        ----------
        data :
            Signal-specific input (price DataFrame, headline list, etc.)

        Returns
        -------
        SignalResult
        """
