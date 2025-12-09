"""
Interactive CLI for content checking

Konsep: Presentation Layer
- Handle user interaction
- Coordinate use cases
- Format output
"""

import asyncio
import logging
from typing import List
from src.domain.entities import CheckResult
from src.domain.exceptions import InvalidInputError, ContentCheckError
from src.application.use_cases.check_content import CheckContentUseCase
from src.application.use_cases.calculate_metrics import CalculateMetricsUseCase
from src.infrastructure.api.pollinations_client import PollinationsClient
from src.infrastructure.config.settings import get_settings
from src.presentation.formatters.result_formatter import ResultFormatter

logger = logging.getLogger(__name__)
settings = get_settings()


class InteractiveChecker:
    """
    Interactive CLI for content checking
    
    Konsep: Controller/Orchestrator
    - Handles user input
    - Calls use cases
    - Displays results
    """
    
    def __init__(self):
        """
        Initialize interactive checker
        
        Konsep: Dependency Injection
        - Create dependencies here (composition root)
        - Inject into use cases
        """
        # Infrastructure layer
        api_client = PollinationsClient()
        
        # Application layer (use cases)
        self.check_use_case = CheckContentUseCase(api_client)
        self.metrics_use_case = CalculateMetricsUseCase()
        
        # Presentation layer
        self.formatter = ResultFormatter()
        
        # State
        self.results: List[CheckResult] = []
        
        logger.info("Interactive checker initialized")
    
    async def run(self) -> None:
        """
        Run interactive session
        
        Main loop:
        1. Display header
        2. Get user input
        3. Process input
        4. Display result
        5. Repeat until exit
        """
        self._print_header()
        
        count = 0
        
        while True:
            try:
                # Get input
                print(self.formatter.format_test_header(count + 1))
                text = input("Input: ").strip()
                
                # Check exit command
                if text.lower() in ['exit', 'quit', 'q']:
                    self._handle_exit()
                    break
                
                # Skip empty input
                if not text:
                    print("⚠️  Input kosong, silakan coba lagi.\n")
                    continue
                
                # Process input
                await self._process_input(text)
                count += 1
                
                # Delay between requests (be nice to API)
                await asyncio.sleep(settings.TEST_DELAY)
                
            except KeyboardInterrupt:
                print("\n\n👋 Program dihentikan oleh user.")
                self._show_summary()
                break
                
            except Exception as e:
                logger.error(f"Unexpected error in main loop: {e}", exc_info=True)
                print(f"\n❌ Unexpected error: {str(e)}")
                print("Silakan coba lagi.\n")
    
    async def _process_input(self, text: str) -> None:
        """
        Process single input
        
        Args:
            text: User input text
        """
        print(f"\n{self.formatter.format_separator()}")
        
        try:
            # Execute use case
            result = await self.check_use_case.execute(text)
            
            # Store result
            self.results.append(result)
            
            # Display result
            formatted = self.formatter.format_result(result)
            print(formatted)
            
        except InvalidInputError as e:
            logger.warning(f"Invalid input: {e}")
            print(f"⚠️  Invalid input: {str(e)}")
            
        except ContentCheckError as e:
            logger.error(f"Content check error: {e}")
            print(f"❌ Check failed: {str(e)}")
            
        except Exception as e:
            logger.error(f"Error processing input: {e}", exc_info=True)
            print(f"❌ Error: {str(e)}")
        
        print(self.formatter.format_separator())
    
    def _handle_exit(self) -> None:
        """Handle exit command"""
        self._show_summary()
        print("\n👋 Terima kasih! Program selesai.")
        print(f"Total tests: {len(self.results)}")
    
    def _show_summary(self) -> None:
        """Show session summary"""
        if not self.results:
            return
        
        # Calculate metrics
        metrics = self.metrics_use_case.execute(self.results)
        
        # Display metrics
        formatted_metrics = self.formatter.format_metrics(metrics)
        print(formatted_metrics)
    
    def _print_header(self) -> None:
        """Print welcome header"""
        header = self.formatter.format_header()
        print(header)


class BatchChecker:
    """
    Batch checker for processing multiple texts
    
    TODO: Implement ini untuk batch processing
    Usage:
        checker = BatchChecker()
        results = await checker.check_batch(["text1", "text2", ...])
    """
    
    def __init__(self):
        api_client = PollinationsClient()
        self.check_use_case = CheckContentUseCase(api_client)
    
    async def check_batch(self, texts: List[str]) -> List[CheckResult]:
        """
        Check multiple texts in batch
        
        Konsep: Concurrent processing with semaphore
        - Process multiple requests concurrently
        - Limit concurrency to avoid overwhelming API
        """
        # TODO: Implement dengan asyncio.gather + semaphore
        pass