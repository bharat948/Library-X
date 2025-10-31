# config_PLAN.md

## Module Purpose
Provides comprehensive configuration management system for the entire library. Handles loading, validation, merging, and runtime updates of configurations from multiple sources (YAML, JSON, environment variables). Ensures type safety, schema compliance, and easy integration with deployment pipelines.

---

## Core Responsibilities

1. **Configuration Loading**
   - Load from YAML, JSON, TOML files
   - Support environment variable interpolation
   - Handle relative and absolute paths
   - Support configuration composition and inheritance
   - Merge configurations from multiple sources

2. **Schema Definition & Validation**
   - Define JSON Schema for all config types
   - Runtime validation of configs
   - Type coercion and defaults
   - Circular reference detection
   - Detailed validation error reporting

3. **Configuration Composition**
   - Support base configs and overrides
   - Environment-specific configs (dev, staging, prod)
   - Profile-based configs
   - Config templating with variables

4. **Runtime Configuration**
   - Support runtime config updates without restart
   - Hot-reload capability for certain configs
   - Config versioning and history
   - Audit logging of config changes

5. **Secrets Management**
   - Secure storage of sensitive config values
   - Integration with secret managers (Vault, AWS Secrets Manager)
   - Secrets rotation support
   - Masking in logs

---

## Public API Interfaces

### **ConfigLoader** (Main Class)
```
Purpose: Primary interface for configuration management

Methods:
  - __init__(base_config_path: Optional[str] = None)
    Initialize loader with optional base config
  
  - load_file(path: str, format: Optional[str] = None) -> Dict
    Load config from file (YAML, JSON, TOML)
    Auto-detect format if not specified
    Return parsed config dict
  
  - load_from_string(content: str, format: str) -> Dict
    Load config from string content
    Supported formats: yaml, json, toml
    Return parsed config dict
  
  - load_from_env(prefix: str = "AGENT_LIB_") -> Dict
    Load config from environment variables
    Convert env var names to nested config
    Example: AGENT_LIB_AGENT_TIMEOUT -> agent.timeout
    Return config dict
  
  - merge_configs(*configs: Dict, strategy: str = "override") -> Dict
    Merge multiple config dicts
    Strategies: "override" (later wins), "deep_merge", "error_on_conflict"
    Return merged config
  
  - validate_config(
      config: Dict,
      schema: Optional[Dict] = None,
      strict: bool = True
    ) -> Tuple[bool, List[str]]
    Validate config against schema
    Return (is_valid, errors)
  
  - interpolate_variables(config: Dict, variables: Dict) -> Dict
    Replace ${var_name} with values from variables dict
    Support nested variable references
    Return config with interpolations applied
  
  - apply_defaults(
      config: Dict,
      defaults: Dict
    ) -> Dict
    Apply default values to missing fields
    Deep merge defaults into config
    Return merged config
  
  - get_config(path: str, default: Any = None) -> Any
    Get value from loaded config by dot-notation path
    Example: get_config("agent.timeout") -> 30
    Return value or default

Properties:
  - config: Dict (current loaded config)
  - schema: Dict (loaded schema)
  - is_validated: bool
  - last_loaded_file: Optional[str]
```

### **AgentLibConfig** (Data Model)
```
Purpose: Root configuration schema for the entire library
Fields:
  - library_version: str = "1.0.0"
  - log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
  - debug_mode: bool = False
  
  - agent: AgentConfigSection
    - timeout_seconds: int = 300
    - max_recursion_steps: int = 25
    - state_checkpointing: CheckpointingConfig
    - cache_enabled: bool = True
    - cache_ttl_seconds: int = 300
  
  - mcp_gateway: MCPGatewayConfigSection
    - enabled: bool = True
    - request_timeout_seconds: int = 30
    - cache_tool_schemas: bool = True
    - tool_schema_cache_ttl_seconds: int = 300
    - max_retries: int = 3
    - servers: Dict[str, MCPServerConfig]
  
  - docker: DockerConfigSection
    - enabled: bool = True
    - socket_path: str = "/var/run/docker.sock"
    - daemon_timeout_seconds: int = 30
    - container_startup_timeout_seconds: int = 60
    - enable_container_logging: bool = True
    - default_resource_limits: ResourceLimits
  
  - observability: ObservabilityConfig
    - structured_logging_enabled: bool = True
    - log_format: Literal["json", "text"] = "json"
    - metrics_enabled: bool = True
    - distributed_tracing_enabled: bool = False
    - tracing_provider: Optional[str] (e.g., "jaeger", "datadog")
  
  - api: APIConfigSection
    - port: int = 8000
    - host: str = "0.0.0.0"
    - enable_docs: bool = True
    - api_key_required: bool = False
  
  - security: SecurityConfigSection
    - allowed_node_types: List[str]
    - resource_limits: ResourceLimits
    - enable_audit_logging: bool = True

Validation Rules:
  - All timeout values must be positive
  - Port must be in range 1-65535
  - Log level must be valid
  - Referenced servers in mcp_gateway.servers must be defined
```

### **CheckpointingConfig** (Data Model)
```
Fields:
  - enabled: bool = True
  - type: Literal["memory", "sqlite", "postgres", "redis"] = "memory"
  - location: Optional[str] (path for sqlite, connection string for postgres)
  - retention_days: int = 30
  - cleanup_interval_hours: int = 24
  - compression_enabled: bool = False
```

### **ObservabilityConfig** (Data Model)
```
Fields:
  - structured_logging_enabled: bool = True
  - log_format: Literal["json", "text"] = "json"
  - log_output: Literal["console", "file", "both"] = "console"
  - log_file_path: Optional[str] (if log_output includes "file")
  - log_file_rotation: Optional[Dict]
    - max_size_mb: int = 100
    - backup_count: int = 5
  - metrics_enabled: bool = True
  - metrics_export_interval_seconds: int = 60
  - distributed_tracing_enabled: bool = False
  - tracing_provider: Optional[str]
  - tracing_sample_rate: float = 1.0 (0.0 - 1.0)
  - tracing_endpoint: Optional[str]
```

---

## Internal Architecture

### **Configuration Loading Pipeline**
```
1. Load base config (if provided)
2. Load environment variables (if prefix specified)
3. Load override config (if provided)
4. Merge all configs (in priority order)
5. Interpolate variables
6. Apply defaults
7. Validate against schema
8. Return final config or raise ValidationError
```

### **Schema Management**
```
SchemaRegistry:
  - Register schemas for each config type
  - Provide schema lookup by config key
  - Schema versioning support
  - JSON Schema validation

ConfigSchema:
  - AgentConfigSchema
  - MCPGatewayConfigSchema
  - DockerConfigSchema
  - ObservabilityConfigSchema
  - etc.
```

### **Validation Engine**
```
ConfigValidator:
  - Validate against JSON Schema
  - Type coercion (e.g., "30" string -> 30 int)
  - Custom validators (port ranges, timeouts, etc.)
  - Cross-field validation
  - Detailed error messages with suggestions
```

### **Interpolation Engine**
```
VariableInterpolator:
  - Replace ${var_name} patterns
  - Support nested variables ${parent.child}
  - Support environment variable refs ${ENV_VAR}
  - Circular reference detection
  - Undefined variable handling
```

---

## Configuration File Examples

### **agent_config.yaml**
```yaml
library_version: "1.0.0"
log_level: "INFO"
debug_mode: false

agent:
  timeout_seconds: 300
  max_recursion_steps: 25
  cache_enabled: true
  cache_ttl_seconds: 300
  state_checkpointing:
    enabled: true
    type: "sqlite"
    location: "./data/checkpoints.db"
    retention_days: 30

mcp_gateway:
  enabled: true
  request_timeout_seconds: 30
  servers:
    filesystem:
      server_name: "filesystem"
      server_type: "remote"
      endpoint: "http://localhost:3000"
    database:
      server_name: "database"
      server_type: "docker"
      endpoint: "/var/run/docker.sock"
      image: "mcp-database-server:latest"
      port_mappings:
        8000: 8000

docker:
  enabled: true
  socket_path: "/var/run/docker.sock"
  container_startup_timeout_seconds: 60
  default_resource_limits:
    memory_mb: 1024
    cpus: 1.0

observability:
  structured_logging_enabled: true
  log_format: "json"
  metrics_enabled: true
```

---

## Environment Variable Support

```
Naming convention: AGENT_LIB_{SECTION}_{KEY}

Examples:
  AGENT_LIB_LOG_LEVEL=DEBUG
  AGENT_LIB_AGENT_TIMEOUT_SECONDS=60
  AGENT_LIB_MCP_GATEWAY_ENABLED=true
  AGENT_LIB_DOCKER_SOCKET_PATH=/var/run/docker.sock
  AGENT_LIB_OBSERVABILITY_TRACING_ENDPOINT=http://localhost:14268

Nested path mapping:
  AGENT_LIB_AGENT__TIMEOUT_SECONDS -> agent.timeout_seconds
  (double underscore for nesting)
```

---

## Configuration Merging Strategy

```
Priority (highest to lowest):
1. Runtime updates (via API)
2. Environment variables
3. Override config file
4. Base config file
5. Built-in defaults

Deep merge for nested objects:
  - Lists: replace (don't merge)
  - Dicts: merge recursively
  - Scalars: override
```

---

## Secrets Management

### **Secret Placeholder Pattern**
```
Use ${SECRET:name} for secret values:

mcp_gateway:
  servers:
    api:
      authentication:
        api_key: ${SECRET:api_service_key}
        
At runtime:
  loader.resolve_secrets({"api_service_key": "sk_..."})
```

### **Secret Providers**
```
Support multiple backends:
1. Environment variables (env://SECRET_NAME)
2. HashiCorp Vault (vault://path/to/secret)
3. AWS Secrets Manager (aws://secret-name)
4. Local file (file:///path/to/secret)
5. Kubernetes Secrets (k8s://namespace/secret)
```

---

## Error Handling

### **Exceptions**
```
ConfigError (base)
  - ConfigFileNotFoundError
  - InvalidConfigFormatError
  - ConfigValidationError (detailed field errors)
  - ConfigMergeError
  - VariableInterpolationError
  - UnresolvedSecretError
  - CircularReferenceError
```

---

## Validation Examples

### **Schema Definition**
```
agent_schema = {
  "type": "object",
  "properties": {
    "timeout_seconds": {
      "type": "integer",
      "minimum": 1,
      "maximum": 3600
    },
    "max_recursion_steps": {
      "type": "integer",
      "minimum": 1,
      "maximum": 1000
    }
  },
  "required": ["timeout_seconds"]
}
```

---

## Configuration Profiles

```
Support environment-specific configs:

config.dev.yaml   - Development settings
config.staging.yaml - Staging settings
config.prod.yaml - Production settings

Selection:
  - ENV=prod python app.py (loads config.prod.yaml)
  - Default: config.yaml
```

---

## Hot Reload Support

```
Supported for certain configs at runtime:
- Log level changes
- Observability settings
- API settings

NOT supported (requires restart):
- Agent state schema changes
- Core resource limits
- Docker socket changes
```

---

## Testing & Validation

### **Built-in Validators**
```
- Port range validation (1-65535)
- Timeout validation (positive, reasonable limits)
- Path existence checking
- URL format validation
- Semver validation
- Enum value checking
```

---

## Observability

### **Configuration Audit Logging**
```
Log all config changes with:
  - timestamp
  - config_key
  - old_value (if applicable)
  - new_value (secrets masked)
  - source (file, env, API)
  - user/service that made change
```

---

## Dependencies

- `pyyaml` (>=6.0): YAML parsing
- `pydantic` (>=2.0): Schema validation and type coercion
- `python-json-logger`: Structured logging
- Optional: `python-dotenv` (for .env file support)

---

## Success Criteria

✓ Load configs from multiple formats (YAML, JSON)  
✓ Environment variable interpolation  
✓ Full schema validation with detailed errors  
✓ Config merging with correct priority  
✓ Secret placeholder support  
✓ Type coercion for common types  
✓ Clear error messages with suggestions  
✓ 100% config validation coverage  
