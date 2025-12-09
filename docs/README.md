# Content Safety Checker 🔍

A clean, well-architected content moderation tool powered by AI.

## 🎯 Features

- **Real-time Content Checking**: Analyze text for inappropriate content
- **Interactive CLI**: User-friendly command-line interface
- **Performance Metrics**: Track accuracy and detection rates
- **Clean Architecture**: Maintainable, testable, scalable code
- **Comprehensive Logging**: Track all operations
- **Error Resilience**: Automatic retries and graceful error handling

## 🏗️ Architecture

This project follows **Clean Architecture** principles:

```
┌─────────────────────────────────────────────┐
│           Presentation Layer                │
│        (CLI, Formatters, UI)                │
├─────────────────────────────────────────────┤
│          Application Layer                  │
│      (Use Cases, Interfaces)                │
├─────────────────────────────────────────────┤
│           Domain Layer                      │
│    (Entities, Business Rules)               │
├─────────────────────────────────────────────┤
│        Infrastructure Layer                 │
│  (API Clients, Database, External Services) │
└─────────────────────────────────────────────┘
```

### Key Principles:
- **Dependency Inversion**: High-level modules don't depend on low-level modules
- **Single Responsibility**: Each class has one job
- **Interface Segregation**: Small, focused interfaces
- **Separation of Concerns**: Business logic separated from technical details

## 📦 Project Structure

```
filterKata/
├── src/
│   ├── domain/              # Core business logic
│   │   ├── entities.py      # Business entities
│   │   ├── enums.py         # Enumerations
│   │   └── exceptions.py    # Custom exceptions
│   │
│   ├── application/         # Use cases
│   │   ├── interfaces/      # Abstract interfaces
│   │   └── use_cases/       # Business workflows
│   │
│   ├── infrastructure/      # External dependencies
│   │   ├── api/            # API clients
│   │   ├── config/         # Configuration
│   │   └── logging/        # Logging setup
│   │
│   └── presentation/        # User interface
│       ├── cli/            # Command-line interface
│       └── formatters/     # Output formatting
│
├── tests/                   # Test suite
│   ├── unit/               # Unit tests
│   ├── integration/        # Integration tests
│   └── fixtures/           # Test data
│
├── .env                     # Environment variables
├── requirements.txt         # Dependencies
└── README.md               # This file
```

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- pip
- Virtual environment (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd filterKata
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env if needed
   ```

### Usage

**Run the interactive checker:**
```bash
python -m src
```

**Run tests:**
```bash
# All tests
pytest

# Unit tests only
pytest tests/unit/ -v

# With coverage
pytest --cov=src --cov-report=html
```

**Code formatting:**
```bash
# Format code
black src/ tests/

# Check code style
flake8 src/ tests/

# Type checking
mypy src/
```

## 📖 Usage Examples

### Interactive Mode

```bash
$ python -m src

============================================================
🔍 CONTENT SAFETY CHECKER - INTERACTIVE MODE
============================================================
Commands:
  • Type text to check
  • Type 'exit', 'quit', or 'q' to quit
============================================================

[Test #1]
Input: Hello, how are you?

============================================================
🟢 SAFE
This is polite, friendly communication with no issues.
Confidence: 90.0%
============================================================

[Test #2]
Input: exit

📊 PERFORMANCE METRICS
============================================================
Total tests: 1
Accuracy: 100.0%

Classification breakdown:
  • Bad words detected: 0 (0.0%)
  • Safe content: 1 (100.0%)
  • Unclear: 0 (0.0%)
  • Errors: 0 (0.0%)
============================================================

👋 Terima kasih! Program selesai.
Total tests: 1
```

## 🧪 Testing

This project follows TDD (Test-Driven Development) principles:

- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test components working together
- **Fixtures**: Reusable test data

**Run specific test types:**
```bash
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# Exclude slow tests
pytest -m "not slow"
```

## 🔧 Configuration

Configuration is managed through `.env` file:

```env
# API Settings
POLLINATIONS_API_URL=https://text.pollinations.ai
API_TIMEOUT=15
MAX_RETRIES=3

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

## 📝 Development

### Adding New Features

1. **Add domain entity** (if needed)
   ```python
   # src/domain/entities.py
   @dataclass
   class NewEntity:
       field: str
   ```

2. **Create interface** (if external dependency)
   ```python
   # src/application/interfaces/new_interface.py
   class INewService(ABC):
       @abstractmethod
       def do_something(self): pass
   ```

3. **Implement use case**
   ```python
   # src/application/use_cases/new_use_case.py
   class NewUseCase:
       def __init__(self, service: INewService):
           self.service = service
       
       def execute(self, input):
           # Business logic
           pass
   ```

4. **Add tests**
   ```python
   # tests/unit/test_new_use_case.py
   def test_new_use_case():
       # Test logic
       pass
   ```

### Code Style

- Follow PEP 8
- Use type hints
- Document with docstrings
- Keep functions small and focused
- Maximum line length: 100 characters

## 🎓 Learning Resources

### Clean Architecture
- [Clean Architecture by Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [The Clean Architecture in Python](https://www.thedigitalcatonline.com/blog/2016/11/14/clean-architectures-in-python-a-step-by-step-example/)

### SOLID Principles
- [SOLID Principles Explained](https://stackify.com/solid-design-principles/)

### Testing
- [Pytest Documentation](https://docs.pytest.org/)
- [Test-Driven Development](https://testdriven.io/blog/modern-tdd/)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Pollinations AI for the content checking API
- Clean Architecture community
- All contributors

## 📮 Contact

Your Name - Fathih Apriandi

Project Link: [https://github.com/Fathandi/filterKata](https://github.com/Fathandi/filterKata)

---

**Built with ❤️ using Clean Architecture principles**