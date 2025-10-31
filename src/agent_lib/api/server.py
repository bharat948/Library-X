from fastapi import FastAPI
from typing import Optional


class AgentAPIServer:
    """
    HTTP REST API server for agent management and execution.
    """

    def __init__(
        self,
        host: str = "0.0.0.0",
        port: int = 8000,
        config: Optional[dict] = None
    ):
        """
        Initialize the FastAPI application.
        """
        self.host = host
        self.port = port
        self.config = config or {}
        self.app = FastAPI()

    def start(self, debug: bool = False) -> None:
        """
        Start the API server.
        """
        import uvicorn
        uvicorn.run(self.app, host=self.host, port=self.port, reload=debug)

    def stop(self) -> None:
        """
        Stop the server gracefully (not implemented).
        """
        # TODO: implement graceful shutdown
        pass

    def run(self) -> None:
        """
        Blocking run of the server.
        """
        self.start(debug=False)
