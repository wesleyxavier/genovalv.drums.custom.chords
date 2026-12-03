class ResourceNotFoundError(LookupError):
    """Raised when a requested job or track does not exist."""


class ArtifactNotReadyError(RuntimeError):
    """Raised when a requested artifact has not been generated yet."""
