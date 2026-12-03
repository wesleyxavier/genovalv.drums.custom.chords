class DomainValidationError(ValueError):
    """Raised when input data violates domain rules."""


class InvalidStateTransitionError(ValueError):
    """Raised when a job attempts an invalid lifecycle state transition."""
