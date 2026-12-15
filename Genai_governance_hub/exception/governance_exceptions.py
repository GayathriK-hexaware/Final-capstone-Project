class GovernanceException(Exception):
    """Base exception for GenAI Governance Hub."""


class RecordNotFoundException(GovernanceException):
    """Raised when a requested ID does not exist."""


class UnapprovedModelException(GovernanceException):
    """BR1: Raised when an unapproved AI model is used."""


class UnapprovedPromptException(GovernanceException):
    """BR2: Raised when a prompt template is not in Approved status."""


class BudgetExceededException(GovernanceException):
    """BR3: Raised when monthly department budget would be exceeded."""


class ResolutionNoteRequiredException(GovernanceException):
    """BR4: Raised when closing a violation without a resolution note."""
