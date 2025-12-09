"""
Unit tests for use cases

Konsep: Testing with mocks
- Mock external dependencies (API client)
- Test business logic in isolation
"""

import pytest
from unittest.mock import Mock, AsyncMock
from src.application.use_cases.check_content import CheckContentUseCase
from src.application.use_cases.calculate_metrics import CalculateMetricsUseCase
from src.domain.entities import ContentCheck, CheckResult
from src.domain.enums import Classification
from src.domain.exceptions import InvalidInputError, ContentCheckError


class TestCheckContentUseCase:
    """Tests for CheckContentUseCase"""
    
    @pytest.fixture
    def mock_checker(self):
        """Create mock checker"""
        mock = Mock()
        mock.check = AsyncMock()
        return mock
    
    @pytest.fixture
    def use_case(self, mock_checker):
        """Create use case with mock checker"""
        return CheckContentUseCase(mock_checker)
    
    @pytest.mark.asyncio
    async def test_execute_valid_input(self, use_case, mock_checker):
        """Test execute with valid input"""
        # Setup mock
        expected_result = CheckResult(
            classification=Classification.SAFE,
            explanation="No issues"
        )
        mock_checker.check.return_value = expected_result
        
        # Execute
        result = await use_case.execute("Hello world")
        
        # Assert
        assert result == expected_result
        mock_checker.check.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_execute_empty_input_raises_error(self, use_case):
        """Test execute with empty input raises error"""
        with pytest.raises(InvalidInputError):
            await use_case.execute("")
    
    @pytest.mark.asyncio
    async def test_execute_whitespace_input_raises_error(self, use_case):
        """Test execute with whitespace input raises error"""
        with pytest.raises(InvalidInputError):
            await use_case.execute("   \n\t  ")
    
    @pytest.mark.asyncio
    async def test_execute_checker_error_propagates(self, use_case, mock_checker):
        """Test that checker errors propagate"""
        # Setup mock to raise error
        mock_checker.check.side_effect = ContentCheckError("API failed")
        
        # Execute & assert
        with pytest.raises(ContentCheckError):
            await use_case.execute("Test")
    
    @pytest.mark.asyncio
    async def test_execute_unexpected_error_wrapped(self, use_case, mock_checker):
        """Test that unexpected errors are wrapped"""
        # Setup mock to raise unexpected error
        mock_checker.check.side_effect = ValueError("Unexpected")
        
        # Execute & assert
        with pytest.raises(ContentCheckError) as exc_info:
            await use_case.execute("Test")
        
        assert "Unexpected" in str(exc_info.value)


class TestCalculateMetricsUseCase:
    """Tests for CalculateMetricsUseCase"""
    
    @pytest.fixture
    def use_case(self):
        """Create use case"""
        return CalculateMetricsUseCase()
    
    def test_execute_with_results(self, use_case):
        """Test execute with results"""
        results = [
            CheckResult(Classification.SAFE, "ok"),
            CheckResult(Classification.BADWORD, "bad"),
            CheckResult(Classification.SAFE, "ok"),
        ]
        
        metrics = use_case.execute(results)
        
        assert metrics.total_tests == 3
        assert metrics.safe_detected == 2
        assert metrics.badword_detected == 1
    
    def test_execute_with_empty_results(self, use_case):
        """Test execute with empty results"""
        metrics = use_case.execute([])
        
        assert metrics.total_tests == 0
        assert metrics.get_accuracy() == 0.0
    
    def test_execute_delegates_to_domain(self, use_case):
        """Test that calculation delegates to domain entity"""
        results = [CheckResult(Classification.SAFE, "ok")]
        
        metrics = use_case.execute(results)
        
        # Verify it's using domain logic (not duplicating)
        assert metrics.total_tests == len(results)