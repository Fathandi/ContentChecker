"""
Interface for metrics calculation

Konsep: Single Responsibility Principle
- Metrics calculation is separate concern
"""

from abc import ABC, abstractmethod
from typing import List
from src.domain.entities import CheckResult, PerformanceMetrics


class IMetricsCalculator(ABC):
    """Interface for calculating performance metrics"""
    
    @abstractmethod
    def calculate(self, results: List[CheckResult]) -> PerformanceMetrics:
        """
        Calculate performance metrics from results
        
        Args:
            results: List of CheckResult objects
            
        Returns:
            PerformanceMetrics with calculated statistics
        """
        pass