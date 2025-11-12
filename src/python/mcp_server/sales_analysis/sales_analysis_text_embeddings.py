#!/usr/bin/env python3
"""
Customer Sales Semantic Search Tool

This module provides semantic search functionality for products using Azure AI Foundry embeddings.
It generates embeddings for user queries and finds similar products using pgvector cosine similarity.

Usage:
    from customer_sales_semantic_search import SemanticSearchTool

    tool = SemanticSearchTool()
    embedding = tool.generate_query_embedding("waterproof electrical box")

Requirements:
    - Azure AI Foundry Project configured
    - azure-ai-projects package
    - azure-identity package
"""

import asyncio
import logging
import os
from pathlib import Path
from typing import List, Optional

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


class SemanticSearchTextEmbedding:
    """Handles semantic search operations using Azure AI Foundry embeddings."""

    def __init__(self) -> None:
        """Initialize the semantic search tool with Azure AI Foundry configuration."""
        # Load environment variables
        self._load_environment()

        # Azure AI Foundry configuration
        self.project_endpoint = os.getenv("PROJECT_ENDPOINT")
        self.model_name = "text-embedding-3-small"
        self.deployment = os.getenv("EMBEDDING_MODEL_DEPLOYMENT_NAME", "text-embedding-3-small")

        # Check if Project endpoint is configured
        if not self.project_endpoint or self.project_endpoint == "<ENDPOINT_URL>":
            logger.warning("Warning: PROJECT_ENDPOINT not configured. Semantic search will not work.")
            self.project_client = None
            return

        # Initialize Azure AI Foundry Project client
        try:
            credential = DefaultAzureCredential()
            self.project_client = AIProjectClient(
                credential=credential,
                endpoint=self.project_endpoint,
            )
            logger.info("Azure AI Foundry Project client initialized successfully")
        except Exception as e:
            logger.error("Failed to initialize Azure AI Foundry Project client: %s", e)
            self.project_client = None

    def _load_environment(self) -> None:
        """Load environment variables from .env files."""
        script_dir = Path(__file__).parent
        # Try to load .env from script directory first, then parent directories
        env_paths = [
            script_dir / ".env",
            script_dir.parent.parent / ".." / "workshop" / ".env",  # Up to workspace root
        ]

        for env_path in env_paths:
            if env_path.exists():
                load_dotenv(env_path)
                break
        else:
            # Fallback to default behavior
            load_dotenv()

    def generate_query_embedding(self, query_text: str) -> Optional[List[float]]:
        """
        Generate embedding for the user's query text using Azure AI Foundry.

        Args:
            query_text: The user's product description query

        Returns:
            List of float values representing the embedding, or None if failed
        """
        if not self.project_client:
            logger.error("Azure AI Foundry Project client not initialized. Cannot generate embeddings.")
            return None

        try:
            logger.info("Generating embedding for query: '%s'", query_text)

            # Generate embedding using Azure AI Foundry inference client
            # Run async code in sync context
            embedding = asyncio.run(self._generate_embedding_async(query_text))

            if embedding:
                logger.info("✓ Generated embedding (dimension: %d)", len(embedding))
            return embedding

        except Exception as e:
            logger.error("Error generating embedding: %s", e)
            return None

    async def _generate_embedding_async(self, query_text: str) -> Optional[List[float]]:
        """Async helper to generate embeddings."""
        try:
            # Get inference client from project client
            inference_client = self.project_client.inference

            # Generate embedding
            response = await inference_client.get_embeddings(input=[query_text], model=self.deployment)

            # Extract embedding from response
            if response and response.data and len(response.data) > 0:
                return response.data[0].embedding
            return None

        except Exception as e:
            logger.error("Async embedding generation failed: %s", e)
            return None

    def is_available(self) -> bool:
        """Check if the semantic search functionality is available."""
        return self.project_client is not None
