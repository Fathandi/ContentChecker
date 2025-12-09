"""
Use Case: Calculate Performance Metrics

Konsep: Single Responsibility - satu use case untuk satu action
"""

import logging
from typing import List
from src.domain.entities import CheckResult, PerformanceMetrics

logger = logging.getLogger(__name__)


class CalculateMetricsUseCase:
    """
    Use case for calculating performance metrics
    
    Note: Ini simple use case, ga perlu interface
    Karena calculation logic ada di domain (PerformanceMetrics.from_results)
    """
    
    def execute(self, results: List[CheckResult]) -> PerformanceMetrics:
        """
        Calculate metrics from check results
        
        Args:
            results: List of CheckResult objects
            
        Returns:
            PerformanceMetrics with statistics
        """
        logger.info(f"Calculating metrics for {len(results)} results")
        
        # Delegate to domain entity (business logic)
        metrics = PerformanceMetrics.from_results(results)
        
        logger.info(
            f"Metrics calculated - "
            f"Accuracy: {metrics.get_accuracy():.1f}%, "
            f"Badword rate: {metrics.badword_rate:.1f}%"
        )
        
        return metrics