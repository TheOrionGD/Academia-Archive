"""
Custom exception classes for the Texnlporx NLP system.
"""

class NLPError(Exception):
    """Base exception for all Texnlporx NLP related errors."""
    pass

class FileLoadError(NLPError):
    """Exception raised when a file fails to load or parse."""
    pass

class ProcessorError(NLPError):
    """Exception raised during processor execution."""
    pass

class ConfigurationError(NLPError):
    """Exception raised when an invalid configuration is provided."""
    pass
