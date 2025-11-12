import logging
import os
import re
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure basic logging to show INFO level messages
logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
logger = logging.getLogger(__name__)


class Config:
    """Configuration class for managing application settings."""

    def __init__(self) -> None:
        """Initialize configuration with environment variables."""
        # Agent configuration
        self._agent_name = "Zava DIY Sales Analysis Agent"

        # Load and clean Azure configuration from environment variables
        self._gpt_model_deployment_name: str = self._clean_env_value(os.environ["GPT_MODEL_DEPLOYMENT_NAME"])
        self._embedding_model_deployment_name: str = self._clean_env_value(
            os.environ["EMBEDDING_MODEL_DEPLOYMENT_NAME"]
        )
        self._project_endpoint: str = self._clean_env_value(os.environ["PROJECT_ENDPOINT"])

        # Load and clean Application Insights connection string
        appinsights_raw = os.environ["APPLICATIONINSIGHTS_CONNECTION_STRING"]
        self._appinsights_connection_string: str = self._clean_env_value(appinsights_raw)
        
        # Voice Assistant / GPT Realtime API configuration
        self._voicelive_endpoint: str = self._clean_env_value(
            os.environ.get("AZURE_VOICELIVE_ENDPOINT", "")
        )
        self._voicelive_api_key: str = self._clean_env_value(
            os.environ.get("AZURE_VOICELIVE_API_KEY", "")
        )
        self._voicelive_model: str = self._clean_env_value(
            os.environ.get("VOICELIVE_MODEL", "gpt-realtime")
        )
        self._voicelive_voice: str = self._clean_env_value(
            os.environ.get("VOICELIVE_VOICE", "en-US-AvaNeural")
        )

        # Model parameters
        self._max_completion_tokens = 4 * 10240
        self._max_prompt_tokens = 20 * 10240
        self._temperature = 0.1
        self._top_p = 0.1

        # Chat/Response timeout settings
        self._response_timeout_seconds = 60

        # Compute dev tunnel URL (optional, only for development)
        self._dev_tunnel_url: str = self._compute_dev_tunnel_url()

        # Always log configuration info
        self._log_config_info()

        # Validate that all required environment variables are set
        self.validate_required_env_vars()

    def _clean_env_value(self, value: str) -> str:
        """Strip surrounding quotes that might be added by Docker."""
        return value.strip('"').strip("'") if value else ""

    def _log_config_info(self) -> None:
        """Log configuration information."""
        logger.info("AGENT_NAME: '%s'", self._agent_name)
        logger.info("GPT_MODEL_DEPLOYMENT_NAME: '%s'", self._gpt_model_deployment_name)
        logger.info("EMBEDDING_MODEL_DEPLOYMENT_NAME: '%s'", self._embedding_model_deployment_name)
        logger.info("PROJECT_ENDPOINT: '%s'", self._project_endpoint)
        logger.info("APPLICATIONINSIGHTS_CONNECTION_STRING: '%s'", self._appinsights_connection_string)
        logger.info("DEV_TUNNEL_URL: '%s'", self._dev_tunnel_url)
        logger.info("VOICELIVE_ENDPOINT: '%s'", self._voicelive_endpoint)
        logger.info("VOICELIVE_MODEL: '%s'", self._voicelive_model)
        logger.info("VOICELIVE_VOICE: '%s'", self._voicelive_voice)

    def _compute_dev_tunnel_url(self) -> str:
        """
        Compute the MCP server URL.
        - Production: Uses MCP_SERVER_URL env var (public MCP App Service)
        - Development (Codespaces): uses dev tunnel for remote access
        """
        # Check for explicit MCP_SERVER_URL (production setup with separate MCP App Service)
        mcp_server_url = os.environ.get("MCP_SERVER_URL")
        if mcp_server_url:
            logger.info("Using configured MCP_SERVER_URL: %s", mcp_server_url)
            return mcp_server_url

        # Check if we're in a production environment (Azure App Service)
        if os.environ.get("WEBSITE_SITE_NAME") or os.environ.get("WEBSITE_INSTANCE_ID"):
            logger.warning("Running in Azure App Service without MCP_SERVER_URL configured")
            logger.warning("MCP tools will be disabled. Set MCP_SERVER_URL to enable database functionality")
            return ""

        # Check if explicitly disabled
        if os.environ.get("DISABLE_DEV_TUNNEL", "").lower() == "true":
            logger.info("Dev tunnel disabled - MCP tools will be unavailable")
            return ""

        try:
            # Look for dev_tunnel.log in the shared scripts directory
            log_file_path = Path(__file__).parent / "dev_tunnel.log"

            if not log_file_path.exists():
                logger.warning("Dev tunnel log file not found - using localhost MCP server")
                mcp_port = os.environ.get("MCP_SERVER_PORT", "8001")
                return f"http://localhost:{mcp_port}/mcp"

            with log_file_path.open("r") as file:
                for line in file:
                    line = line.strip()
                    if line.startswith("Connect via browser:"):
                        # Extract URLs from the line
                        urls_part = line.split("Connect via browser:")[1].strip()
                        urls = [url.strip() for url in urls_part.split(",")]
                        if len(urls) >= 2:
                            # Use the second URL and append /mcp
                            return urls[1].rstrip("/") + "/mcp"

            # remove the file if we reach here
            log_file_path.unlink(missing_ok=True)
            logger.warning("Dev tunnel URL not found in log file - using localhost MCP server")
            mcp_port = os.environ.get("MCP_SERVER_PORT", "8001")
            return f"http://localhost:{mcp_port}/mcp"

        except Exception as e:
            logger.warning(f"Could not read dev tunnel log: {e} - using localhost MCP server")
            mcp_port = os.environ.get("MCP_SERVER_PORT", "8001")
            return f"http://localhost:{mcp_port}/mcp"

    # Properties for all configuration values
    @property
    def agent_name(self) -> str:
        """Returns the agent name."""
        return self._agent_name

    @property
    def gpt_model_deployment_name(self) -> str:
        """Returns the GPT model deployment name."""
        return self._gpt_model_deployment_name

    @property
    def embedding_model_deployment_name(self) -> str:
        """Returns the embedding model deployment name."""
        return self._embedding_model_deployment_name

    @property
    def project_endpoint(self) -> str:
        """Returns the project endpoint."""
        return self._project_endpoint

    @property
    def applicationinsights_connection_string(self) -> str:
        """
        Returns the Application Insights connection string with cleaned endpoint URLs.
        Ensures endpoint URLs do not have trailing slashes.
        """
        if not self._appinsights_connection_string:
            return ""

        # Remove trailing slashes from IngestionEndpoint and LiveEndpoint
        return re.sub(
            r"(IngestionEndpoint|LiveEndpoint)=([^;]+)/",
            r"\1=\2",
            self._appinsights_connection_string,
        )

    @property
    def dev_tunnel_url(self) -> str:
        """Returns the dev tunnel URL."""
        return self._dev_tunnel_url

    @property
    def max_completion_tokens(self) -> int:
        """Returns the maximum completion tokens."""
        return self._max_completion_tokens

    @property
    def max_prompt_tokens(self) -> int:
        """Returns the maximum prompt tokens."""
        return self._max_prompt_tokens

    @property
    def temperature(self) -> float:
        """Returns the temperature setting."""
        return self._temperature

    @property
    def top_p(self) -> float:
        """Returns the top_p setting."""
        return self._top_p

    @property
    def response_timeout_seconds(self) -> int:
        """Returns the response timeout in seconds."""
        return self._response_timeout_seconds
    
    @property
    def voicelive_endpoint(self) -> str:
        """Returns the VoiceLive endpoint."""
        return self._voicelive_endpoint
    
    @property
    def voicelive_api_key(self) -> str:
        """Returns the VoiceLive API key."""
        return self._voicelive_api_key
    
    @property
    def voicelive_model(self) -> str:
        """Returns the VoiceLive model name."""
        return self._voicelive_model
    
    @property
    def voicelive_voice(self) -> str:
        """Returns the VoiceLive voice name."""
        return self._voicelive_voice

    class Rls:
        """RLS configuration for PostgreSQL Row Level Security."""

        ZAVA_HEADOFFICE_USER_ID: str = "00000000-0000-0000-0000-000000000000"
        ZAVA_SEATTLE_USER_ID: str = "f47ac10b-58cc-4372-a567-0e02b2c3d479"
        ZAVA_BELLEVUE_USER_ID: str = "6ba7b810-9dad-11d1-80b4-00c04fd430c8"
        ZAVA_TACOMA_USER_ID: str = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
        ZAVA_SPOKANE_USER_ID: str = "d8e9f0a1-b2c3-4567-8901-234567890abc"
        ZAVA_EVERETT_USER_ID: str = "3b9ac9fa-cd5e-4b92-a7f2-b8c1d0e9f2a3"
        ZAVA_REDOND_USER_ID: str = "e7f8a9b0-c1d2-3e4f-5678-90abcdef1234"
        ZAVA_KIRKLAND_USER_ID: str = "9c8b7a65-4321-fed0-9876-543210fedcba"
        ZAVA_ONLINE_USER_ID: str = "2f4e6d8c-1a3b-5c7e-9f0a-b2d4f6e8c0a2"

    def validate_required_env_vars(self) -> None:
        """
        Validate that all required environment variables are set.

        Raises:
            ValueError: If any required environment variables are missing or invalid
        """
        missing_vars = []

        if not self._project_endpoint:
            missing_vars.append("PROJECT_ENDPOINT")
        if not self._gpt_model_deployment_name:
            missing_vars.append("GPT_MODEL_DEPLOYMENT_NAME")
        if not self._embedding_model_deployment_name:
            missing_vars.append("EMBEDDING_MODEL_DEPLOYMENT_NAME")
        if not self.applicationinsights_connection_string:
            missing_vars.append("APPLICATIONINSIGHTS_CONNECTION_STRING")

        if missing_vars:
            raise ValueError(f"Missing or invalid required environment variables: {', '.join(missing_vars)}")
