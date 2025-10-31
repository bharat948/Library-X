import requests
from typing import List, Dict, Any
from .config import MCPServerConfig
from agent_lib.shared.exceptions import AgentLibError


class ServerConnector:
    """
    Manage single MCP server connection and tool interactions.
    """

    def __init__(self, config: MCPServerConfig) -> None:
        self.config = config
        self.base_url = config.endpoint
        self.session = requests.Session()

    def connect(self) -> None:
        """
        Perform initial health check and authentication if required.
        """
        try:
            resp = self.session.get(f"{self.base_url}/health", timeout=self.config.request_timeout_seconds)
            resp.raise_for_status()
        except Exception as e:
            raise AgentLibError(f"Health check failed for {self.config.server_name}") from e

    def disconnect(self) -> None:
        """
        Close session and cleanup.
        """
        self.session.close()

    def list_tools(self) -> List[Dict[str, Any]]:
        """
        Retrieve list of available tools and schemas from server.
        """
        resp = self.session.get(f"{self.base_url}/tools", timeout=self.config.request_timeout_seconds)
        resp.raise_for_status()
        return resp.json()

    def invoke_tool(
        self,
        tool_name: str,
        parameters: Dict[str, Any],
        timeout: int
    ) -> Dict[str, Any]:
        """
        Invoke a tool on this server.
        """
        url = f"{self.base_url}/tools/{tool_name}/invoke"
        resp = self.session.post(url, json={"parameters": parameters}, timeout=timeout or self.config.request_timeout_seconds)
        resp.raise_for_status()
        return resp.json()
