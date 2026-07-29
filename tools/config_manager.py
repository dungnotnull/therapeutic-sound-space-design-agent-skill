"""
config_manager.py — Production-grade configuration management for therapeutic-sound-space-design
Provides environment variable support, configuration validation, and secrets management.
Implements hierarchical configuration loading with strong typing and comprehensive validation.
"""

import json
import logging
import os
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Type, TypeVar, get_type_hints
import yaml


logger = logging.getLogger(__name__)

T = TypeVar("T", bound="BaseConfig")


class ConfigValidationError(Exception):
    """Configuration validation error."""

    def __init__(self, message: str, field: str, value: Any = None):
        self.message = message
        self.field = field
        self.value = value
        super().__init__(f"Config validation failed for '{field}': {message}")


class Environment(Enum):
    """Environment types."""
    DEVELOPMENT = "development"
    TESTING = "testing"
    STAGING = "staging"
    PRODUCTION = "production"


@dataclass
class DatabaseConfig:
    """Database configuration."""
    host: str = "localhost"
    port: int = 5432
    database: str = "therapeutic_sound"
    username: str = "postgres"
    password: str = ""  # Load from environment
    pool_size: int = 10
    max_overflow: int = 20
    pool_timeout: int = 30
    pool_recycle: int = 3600

    def validate(self) -> List[ConfigValidationError]:
        """Validate database configuration."""
        errors = []

        if not self.host:
            errors.append(ConfigValidationError("host is required", "host"))
        if self.port < 1 or self.port > 65535:
            errors.append(ConfigValidationError("port must be 1-65535", "port", self.port))
        if not self.database:
            errors.append(ConfigValidationError("database name is required", "database"))
        if not self.username:
            errors.append(ConfigValidationError("username is required", "username"))
        if self.pool_size < 1:
            errors.append(ConfigValidationError("pool_size must be >= 1", "pool_size"))
        if self.max_overflow < 0:
            errors.append(ConfigValidationError("max_overflow must be >= 0", "max_overflow"))

        return errors


@dataclass
class APIConfig:
    """External API configuration."""
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0
    rate_limit_requests: int = 100
    rate_limit_period: int = 60
    user_agent: str = "therapeutic-sound-space-design/1.0"

    def validate(self) -> List[ConfigValidationError]:
        """Validate API configuration."""
        errors = []

        if self.timeout < 1:
            errors.append(ConfigValidationError("timeout must be >= 1", "timeout"))
        if self.max_retries < 0:
            errors.append(ConfigValidationError("max_retries must be >= 0", "max_retries"))
        if self.retry_delay < 0:
            errors.append(ConfigValidationError("retry_delay must be >= 0", "retry_delay"))
        if self.rate_limit_requests < 1:
            errors.append(ConfigValidationError("rate_limit_requests must be >= 1", "rate_limit_requests"))

        return errors


@dataclass
class LoggingConfig:
    """Logging configuration."""
    level: str = "INFO"
    format: str = "json"
    log_dir: str = "logs"
    max_file_size_mb: int = 100
    max_files: int = 10
    console_output: bool = True

    def validate(self) -> List[ConfigValidationError]:
        """Validate logging configuration."""
        errors = []

        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.level.upper() not in valid_levels:
            errors.append(ConfigValidationError(
                f"level must be one of {valid_levels}", "level", self.level
            ))

        if self.max_file_size_mb < 1:
            errors.append(ConfigValidationError("max_file_size_mb must be >= 1", "max_file_size_mb"))

        if self.max_files < 1:
            errors.append(ConfigValidationError("max_files must be >= 1", "max_files"))

        return errors


@dataclass
class SecurityConfig:
    """Security configuration."""
    secret_key: str = ""  # Load from environment
    allowed_hosts: List[str] = field(default_factory=lambda: ["*"])
    cors_origins: List[str] = field(default_factory=list)
    enable_csrf: bool = True
    session_timeout: int = 3600
    max_login_attempts: int = 5
    password_min_length: int = 12

    def validate(self) -> List[ConfigValidationError]:
        """Validate security configuration."""
        errors = []

        if not self.secret_key:
            errors.append(ConfigValidationError("secret_key is required", "secret_key"))

        if len(self.secret_key) < 32:
            errors.append(ConfigValidationError("secret_key must be >= 32 characters", "secret_key"))

        if self.session_timeout < 60:
            errors.append(ConfigValidationError("session_timeout must be >= 60", "session_timeout"))

        if self.max_login_attempts < 1:
            errors.append(ConfigValidationError("max_login_attempts must be >= 1", "max_login_attempts"))

        return errors


@dataclass
class KnowledgeConfig:
    """Knowledge base configuration."""
    keywords: List[str] = field(default_factory=list)
    arxiv_categories: List[str] = field(default_factory=list)
    arxiv_base_url: str = "https://export.arxiv.org/api/query"
    semantic_scholar_base_url: str = "https://api.semanticscholar.org/graph/v1/paper/search"
    rss_feeds: List[str] = field(default_factory=list)
    scoring_weights: Dict[str, float] = field(default_factory=dict)
    max_results_per_source: int = 15
    max_new_entries_per_run: int = 25

    def validate(self) -> List[ConfigValidationError]:
        """Validate knowledge configuration."""
        errors = []

        if not self.keywords:
            errors.append(ConfigValidationError("keywords cannot be empty", "keywords"))

        if not self.arxiv_categories:
            errors.append(ConfigValidationError("arxiv_categories cannot be empty", "arxiv_categories"))

        if not self.arxiv_base_url:
            errors.append(ConfigValidationError("arxiv_base_url is required", "arxiv_base_url"))

        if not self.semantic_scholar_base_url:
            errors.append(ConfigValidationError("semantic_scholar_base_url is required", "semantic_scholar_base_url"))

        # Validate URL formats
        url_pattern = re.compile(r"^https?://")
        for url in [self.arxiv_base_url, self.semantic_scholar_base_url] + self.rss_feeds:
            if url and not url_pattern.match(url):
                errors.append(ConfigValidationError(f"Invalid URL format: {url}", "rss_feeds", url))

        # Validate scoring weights
        if self.scoring_weights:
            total_weight = sum(self.scoring_weights.values())
            if abs(total_weight - 1.0) > 0.01:
                errors.append(ConfigValidationError(
                    f"Scoring weights must sum to 1.0, got {total_weight}", "scoring_weights"
                ))

        return errors


@dataclass
class PipelineConfig:
    """Pipeline configuration."""
    request_timeout: int = 30
    retry_max: int = 3
    retry_base_delay: float = 2.0
    rate_limit_delay: float = 1.0
    staleness_threshold_days: int = 730

    def validate(self) -> List[ConfigValidationError]:
        """Validate pipeline configuration."""
        errors = []

        if self.request_timeout < 1:
            errors.append(ConfigValidationError("request_timeout must be >= 1", "request_timeout"))

        if self.retry_max < 0:
            errors.append(ConfigValidationError("retry_max must be >= 0", "retry_max"))

        if self.retry_base_delay < 0:
            errors.append(ConfigValidationError("retry_base_delay must be >= 0", "retry_base_delay"))

        if self.staleness_threshold_days < 0:
            errors.append(ConfigValidationError("staleness_threshold_days must be >= 0", "staleness_threshold_days"))

        return errors


@dataclass
class MonitoringConfig:
    """Monitoring configuration."""
    enabled: bool = True
    metrics_port: int = 9090
    health_check_interval: int = 60
    alert_webhook_url: str = ""
    alert_email: str = ""

    def validate(self) -> List[ConfigValidationError]:
        """Validate monitoring configuration."""
        errors = []

        if self.metrics_port < 1 or self.metrics_port > 65535:
            errors.append(ConfigValidationError("metrics_port must be 1-65535", "metrics_port"))

        if self.health_check_interval < 1:
            errors.append(ConfigValidationError("health_check_interval must be >= 1", "health_check_interval"))

        return errors


@dataclass
class AppConfig:
    """Main application configuration."""
    environment: Environment = Environment.DEVELOPMENT
    debug: bool = True
    timezone: str = "UTC"
    locale: str = "en"

    # Sub-configurations
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    api: APIConfig = field(default_factory=APIConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)
    knowledge: KnowledgeConfig = field(default_factory=KnowledgeConfig)
    pipeline: PipelineConfig = field(default_factory=PipelineConfig)
    monitoring: MonitoringConfig = field(default_factory=MonitoringConfig)

    def validate(self) -> List[ConfigValidationError]:
        """Validate entire configuration."""
        errors = []

        # Validate all sub-configs
        errors.extend(self.database.validate())
        errors.extend(self.api.validate())
        errors.extend(self.logging.validate())
        errors.extend(self.security.validate())
        errors.extend(self.knowledge.validate())
        errors.extend(self.pipeline.validate())
        errors.extend(self.monitoring.validate())

        # Validate top-level fields
        valid_timezones = ["UTC", "America/New_York", "America/Los_Angeles", "Europe/London"]
        if self.timezone not in valid_timezones:
            errors.append(ConfigValidationError(
                f"timezone must be one of {valid_timezones}", "timezone", self.timezone
            ))

        return errors


class ConfigManager:
    """
    Configuration manager with environment variable support and validation.

    Provides hierarchical configuration loading from files and environment
    variables with strong typing and comprehensive validation.
    """

    def __init__(self, config_dir: Optional[Path] = None, environment: Optional[Environment] = None):
        """
        Initialize configuration manager.

        Args:
            config_dir: Directory containing config files
            environment: Environment to load (default: from ENV or DEVELOPMENT)
        """
        if config_dir is None:
            project_root = Path(__file__).resolve().parent.parent
            config_dir = project_root

        self.config_dir = Path(config_dir)
        self.environment = environment or self._detect_environment()

        self._config: Optional[AppConfig] = None
        self._config_path: Optional[Path] = None

        logger.info(f"ConfigManager initialized: environment={self.environment.value}, dir={self.config_dir}")

    def _detect_environment(self) -> Environment:
        """Detect environment from environment variables."""
        env = os.environ.get("ENVIRONMENT", os.environ.get("ENV", "development")).lower()

        try:
            return Environment(env)
        except ValueError:
            logger.warning(f"Unknown environment '{env}', defaulting to DEVELOPMENT")
            return Environment.DEVELOPMENT

    def _load_yaml_file(self, filename: str) -> Dict[str, Any]:
        """Load YAML configuration file."""
        file_path = self.config_dir / filename

        if not file_path.exists():
            logger.debug(f"Config file not found: {file_path}")
            return {}

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            logger.info(f"Loaded config from: {file_path}")
            return data
        except Exception as e:
            logger.error(f"Failed to load {filename}: {e}")
            return {}

    def _apply_env_overrides(self, config_dict: Dict[str, Any]) -> None:
        """Apply environment variable overrides to config dictionary."""
        env_mapping = {
            # Database
            "DB_HOST": ("database", "host"),
            "DB_PORT": ("database", "port"),
            "DB_NAME": ("database", "database"),
            "DB_USER": ("database", "username"),
            "DB_PASSWORD": ("database", "password"),

            # API
            "API_TIMEOUT": ("api", "timeout"),
            "API_MAX_RETRIES": ("api", "max_retries"),

            # Logging
            "LOG_LEVEL": ("logging", "level"),
            "LOG_DIR": ("logging", "log_dir"),

            # Security
            "SECRET_KEY": ("security", "secret_key"),
            "ALLOWED_HOSTS": ("security", "allowed_hosts"),

            # Monitoring
            "METRICS_PORT": ("monitoring", "metrics_port"),
        }

        for env_var, (section, key) in env_mapping.items():
            value = os.environ.get(env_var)
            if value is not None:
                # Ensure section exists
                if section not in config_dict:
                    config_dict[section] = {}

                # Type conversion
                if key in ["port", "timeout", "max_retries", "metrics_port"]:
                    value = int(value)
                elif key in ["retry_delay"]:
                    value = float(value)
                elif key in ["allowed_hosts", "cors_origins"]:
                    value = [v.strip() for v in value.split(",")]

                config_dict[section][key] = value
                logger.debug(f"Applied env override: {env_var} -> {section}.{key}")

    def _dict_to_dataclass(self, data: Dict[str, Any], cls: Type[T]) -> T:
        """Convert dictionary to dataclass instance."""
        type_hints = get_type_hints(cls)

        kwargs = {}
        for key, hint in type_hints.items():
            if key in data:
                value = data[key]

                # Handle nested dataclasses
                if hasattr(hint, "__dataclass_fields__"):
                    if isinstance(value, dict):
                        kwargs[key] = self._dict_to_dataclass(value, hint)
                    else:
                        kwargs[key] = value
                else:
                    kwargs[key] = value

        return cls(**kwargs)

    def load_config(self, reload: bool = False) -> AppConfig:
        """
        Load application configuration.

        Args:
            reload: Force reload even if already loaded

        Returns:
            AppConfig instance
        """
        if self._config is not None and not reload:
            return self._config

        # Load base config
        config_dict = self._load_yaml_file("config.yaml")

        # Load environment-specific config
        env_config = self._load_yaml_file(f"config.{self.environment.value}.yaml")
        config_dict = self._deep_merge(config_dict, env_config)

        # Apply environment variable overrides
        self._apply_env_overrides(config_dict)

        # Convert to dataclass
        self._config = self._dict_to_dataclass(config_dict, AppConfig)

        # Validate configuration
        errors = self._config.validate()
        if errors:
            error_messages = [e.message for e in errors]
            raise ConfigValidationError(
                f"Configuration validation failed with {len(errors)} errors: " +
                "; ".join(error_messages),
                "config"
            )

        logger.info(f"Configuration loaded successfully for {self.environment.value} environment")
        return self._config

    def _deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge override dictionary into base."""
        result = base.copy()

        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value

        return result

    def get_config(self) -> AppConfig:
        """Get current configuration (loads if necessary)."""
        if self._config is None:
            return self.load_config()
        return self._config

    def reload(self) -> AppConfig:
        """Force reload configuration."""
        return self.load_config(reload=True)

    def export_config(self, include_secrets: bool = False) -> Dict[str, Any]:
        """
        Export current configuration as dictionary.

        Args:
            include_secrets: Include sensitive fields

        Returns:
            Configuration dictionary
        """
        config = self.get_config()

        # Convert to dict using dataclass asdict
        from dataclasses import asdict
        config_dict = asdict(config)

        # Remove secrets if requested
        if not include_secrets:
            config_dict["database"]["password"] = "***REDACTED***"
            config_dict["security"]["secret_key"] = "***REDACTED***"

        return config_dict

    def save_config_template(self, output_path: Optional[Path] = None) -> Path:
        """
        Save configuration template file.

        Args:
            output_path: Output file path

        Returns:
            Path to saved template
        """
        if output_path is None:
            output_path = self.config_dir / "config.template.yaml"

        config_dict = self.export_config(include_secrets=False)
        config_dict["environment"] = "development"
        config_dict["debug"] = True

        with open(output_path, "w", encoding="utf-8") as f:
            yaml.dump(config_dict, f, default_flow_style=False, sort_keys=False)

        logger.info(f"Config template saved to: {output_path}")
        return output_path


# Singleton instance
_config_manager: Optional[ConfigManager] = None


def get_config_manager(config_dir: Optional[Path] = None) -> ConfigManager:
    """Get singleton configuration manager instance."""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager(config_dir)
    return _config_manager


def get_config() -> AppConfig:
    """Get current application configuration."""
    return get_config_manager().get_config()


# CLI interface
def main():
    """CLI interface for configuration management."""
    import argparse

    parser = argparse.ArgumentParser(description="Configuration management CLI")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Validate command
    validate_parser = subparsers.add_parser("validate", help="Validate configuration")
    validate_parser.add_argument("--config", type=str, help="Config file path")

    # Export command
    export_parser = subparsers.add_parser("export", help="Export configuration")
    export_parser.add_argument("--output", type=str, help="Output file path")
    export_parser.add_argument("--include-secrets", action="store_true", help="Include sensitive fields")

    # Template command
    template_parser = subparsers.add_parser("template", help="Generate config template")
    template_parser.add_argument("--output", type=str, help="Output file path")

    # Set environment
    env_parser = subparsers.add_parser("set-env", help="Set environment")
    env_parser.add_argument("environment", choices=["development", "testing", "staging", "production"])

    args = parser.parse_args()

    try:
        if args.command == "validate":
            if args.config:
                manager = ConfigManager(config_dir=Path(args.config).parent)
            else:
                manager = get_config_manager()

            config = manager.load_config()
            print("✓ Configuration is valid")

        elif args.command == "export":
            manager = get_config_manager()
            config_dict = manager.export_config(include_secrets=args.include_secrets)

            if args.output:
                with open(args.output, "w") as f:
                    if args.output.endswith(".json"):
                        json.dump(config_dict, f, indent=2)
                    else:
                        yaml.dump(config_dict, f, default_flow_style=False)
                print(f"Configuration exported to: {args.output}")
            else:
                print(json.dumps(config_dict, indent=2))

        elif args.command == "template":
            manager = get_config_manager()
            output_path = Path(args.output) if args.output else None
            saved_path = manager.save_config_template(output_path)
            print(f"Config template saved to: {saved_path}")

        elif args.command == "set-env":
            os.environ["ENVIRONMENT"] = args.environment
            print(f"Environment set to: {args.environment}")
            print("This affects the current session only. Set ENVIRONMENT environment variable permanently.")

        else:
            parser.print_help()

    except ConfigValidationError as e:
        print(f"✗ Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
