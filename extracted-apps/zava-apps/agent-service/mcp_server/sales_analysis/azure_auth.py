"""Azure Managed Identity authentication for PostgreSQL."""

import logging
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from azure.identity.aio import DefaultAzureCredential as DefaultAzureCredentialType
else:
    DefaultAzureCredentialType = object

try:
    from azure.identity.aio import DefaultAzureCredential
    AZURE_IDENTITY_AVAILABLE = True
except ImportError:
    AZURE_IDENTITY_AVAILABLE = False
    DefaultAzureCredential = None

logger = logging.getLogger(__name__)

# PostgreSQL resource ID for Azure AD authentication
POSTGRES_RESOURCE_ID = "https://ossrdbms-aad.database.windows.net/.default"


class AzureAuthProvider:
    """Provides Azure AD tokens for PostgreSQL authentication using Managed Identity."""
    
    def __init__(self) -> None:
        """Initialize the Azure authentication provider."""
        self._credential: Optional[object] = None
        self._token_cache: Optional[str] = None
        
    async def __aenter__(self) -> "AzureAuthProvider":
        """Async context manager entry."""
        if AZURE_IDENTITY_AVAILABLE and DefaultAzureCredential:
            self._credential = DefaultAzureCredential()
        return self
        
    async def __aexit__(self, exc_type: Optional[type], exc_val: Optional[Exception], exc_tb: Optional[object]) -> None:
        """Async context manager exit."""
        if self._credential and hasattr(self._credential, 'close'):
            await self._credential.close()
            self._credential = None
            
    async def get_token(self) -> Optional[str]:
        """
        Get Azure AD access token for PostgreSQL.
        
        Returns:
            Access token string or None if not using Managed Identity
        """
        if not AZURE_IDENTITY_AVAILABLE:
            logger.warning("Azure Identity SDK not available - using password authentication")
            return None
            
        if not self._credential:
            logger.warning("No credential configured - using password authentication")
            return None
            
        try:
            # Get token for PostgreSQL resource
            token_result = await self._credential.get_token(POSTGRES_RESOURCE_ID)
            self._token_cache = token_result.token
            logger.info("✅ Successfully obtained Azure AD token for PostgreSQL")
            return self._token_cache
        except Exception as e:
            logger.error(f"❌ Failed to get Azure AD token: {e}")
            logger.warning("Falling back to password authentication")
            return None
