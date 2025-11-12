#!/usr/bin/env python3
"""
Chart Generation Tool for MCP Server

Generates charts from SQL query results and returns them as base64 encoded images.
"""

import base64
import io
import logging
from typing import Any, Dict, List, Optional

import matplotlib
import matplotlib.pyplot as plt

# Use non-interactive backend for server environment
matplotlib.use('Agg')

logger = logging.getLogger(__name__)


class ChartGenerator:
    """Handles chart generation from query results."""

    def __init__(self):
        """Initialize chart generator."""
        # Set default style
        plt.style.use('seaborn-v0_8-darkgrid')

    def generate_pie_chart(
        self,
        data: List[Dict[str, Any]],
        label_column: str,
        value_column: str,
        title: str = "Sales Distribution"
    ) -> Optional[str]:
        """
        Generate a pie chart from query results.

        Args:
            data: List of dictionaries containing query results
            label_column: Column name to use for labels
            value_column: Column name to use for values
            title: Chart title

        Returns:
            Base64 encoded PNG image or None if failed
        """
        try:
            if not data:
                logger.warning("No data provided for pie chart")
                return None

            # Extract labels and values
            labels = [str(row.get(label_column, '')) for row in data]
            values = [float(row.get(value_column, 0)) for row in data]

            # Create figure
            fig, ax = plt.subplots(figsize=(10, 8))
            
            # Create pie chart
            ax.pie(values, labels=labels, autopct='%1.1f%%', startangle=90)
            ax.set_title(title, fontsize=16, fontweight='bold')
            
            # Equal aspect ratio ensures circular pie
            ax.axis('equal')

            # Save to bytes
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
            plt.close(fig)
            buf.seek(0)

            # Encode to base64
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            logger.info("✓ Generated pie chart with %d segments", len(labels))
            
            return img_base64

        except Exception as e:
            logger.error("Failed to generate pie chart: %s", e)
            return None

    def generate_bar_chart(
        self,
        data: List[Dict[str, Any]],
        label_column: str,
        value_column: str,
        title: str = "Sales Comparison",
        horizontal: bool = False
    ) -> Optional[str]:
        """
        Generate a bar chart from query results.

        Args:
            data: List of dictionaries containing query results
            label_column: Column name to use for x-axis labels
            value_column: Column name to use for y-axis values
            title: Chart title
            horizontal: If True, create horizontal bar chart

        Returns:
            Base64 encoded PNG image or None if failed
        """
        try:
            if not data:
                logger.warning("No data provided for bar chart")
                return None

            # Extract labels and values
            labels = [str(row.get(label_column, '')) for row in data]
            values = [float(row.get(value_column, 0)) for row in data]

            # Create figure
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # Create bar chart
            if horizontal:
                ax.barh(labels, values)
                ax.set_xlabel('Value', fontsize=12)
                ax.set_ylabel(label_column.replace('_', ' ').title(), fontsize=12)
            else:
                ax.bar(labels, values)
                ax.set_xlabel(label_column.replace('_', ' ').title(), fontsize=12)
                ax.set_ylabel(value_column.replace('_', ' ').title(), fontsize=12)
                plt.xticks(rotation=45, ha='right')
            
            ax.set_title(title, fontsize=16, fontweight='bold')
            ax.grid(True, alpha=0.3)

            # Save to bytes
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
            plt.close(fig)
            buf.seek(0)

            # Encode to base64
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            logger.info("✓ Generated bar chart with %d bars", len(labels))
            
            return img_base64

        except Exception as e:
            logger.error("Failed to generate bar chart: %s", e)
            return None
