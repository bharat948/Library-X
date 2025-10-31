class AgentError(Exception):
    pass


class AgentBuildError(AgentError):
    pass


class AgentExecutionError(AgentError):
    pass


class AgentValidationError(AgentError):
    pass


class ToolExecutionError(AgentError):
    pass


