from typing import List, Optional, Dict, Any
from .config import MCPServerConfig
from .server_connector import ServerConnector
from .protocol_handler import MCPProtocolHandler
from agent_lib.shared.exceptions import AgentLibError


class MCPGateway:
    """
    Primary interface for MCP server integration.
    """

    def __init__(self, configs: Optional[List[MCPServerConfig]] = None) -> None:
        """
        Initialize gateway with optional list of server configurations.
        """
        self.servers: Dict[str, ServerConnector] = {}
        if configs:
            for cfg in configs:
                self.register_server(cfg)

    def register_server(self, config: MCPServerConfig) -> bool:
        """
        Register and connect to an MCP server.
        Returns True on success.
        """
        if config.server_name in self.servers:
            raise AgentLibError(f"Server '{config.server_name}' already registered")
        connector = ServerConnector(config)
        connector.connect()
        self.servers[config.server_name] = connector
        return True

    def unregister_server(self, server_name: str) -> bool:
        """
        Unregister and disconnect from an MCP server.
        """
        if server_name not in self.servers:
            raise AgentLibError(f"Server '{server_name}' not found")
        self.servers[server_name].disconnect()
        del self.servers[server_name]
        return True

    def list_servers(self) -> List[str]:
        """
        List names of registered MCP servers.
        """
        return list(self.servers.keys())

    def discover_tools(self, server_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Query and cache available tools from one or all servers.
        """
        tools = []
        targets = [server_name] if server_name else self.servers.keys()
        for name in targets:
            connector = self.servers.get(name)
            if not connector:
                continue
            schema_list = connector.list_tools()
            tools.extend(schema_list)
        return tools

    def invoke_tool(
        self,
        tool_name: str,
        parameters: Dict[str, Any],
        server_name: Optional[str] = None,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Execute a tool by name on a specific or any server.
        """
        # TODO: implement selection and invocation
        raise NotImplementedError("invoke_tool not yet implemented")

    def validate_tool_input(
        self,
        tool_name: str,
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate parameters against tool schema.
        """
        # TODO: implement input validation
        raise NotImplementedError("validate_tool_input not yet implemented")
