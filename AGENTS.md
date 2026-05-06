# Project Rules

## Testing Requirements

### Unit Testing with pytest

After adding any new feature, corresponding unit tests must be added using pytest. When related code is updated, check if the tests need to be updated as well.

**Test Location:** All unit tests should be stored in `tests/unit` directory.

**Requirements:**
- Use pytest as the testing framework
- Write tests that cover the main functionality of new features
- Update existing tests when related code changes
- Follow pytest conventions for test naming and structure
- Ensure tests are isolated and independent

**Example Test Structure:**
```python
# tests/unit/test_feature.py
import pytest

def test_feature_functionality():
    """Test description."""
    # Arrange
    # Act
    # Assert
    assert True
```

## Logging Requirements

### Basic Logging Functionality

The application must include basic logging functionality with three levels: INFO, WARNING, and ERROR.

**Requirements:**
- Use Python's built-in `logging` module
- Configure logging with at least three levels: INFO, WARNING, ERROR
- Log important application events, warnings, and errors
- Include timestamp, log level, and message in log output
- Configure appropriate log handlers (console and/or file)

**Example Logging Configuration:**
```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Console output
        logging.FileHandler('app.log')  # File output (optional)
    ]
)

logger = logging.getLogger(__name__)

# Usage
logger.info("Application started")
logger.warning("Configuration file not found, using defaults")
logger.error("Failed to connect to database")
```

**Logging Guidelines:**
- Use INFO for normal operational messages
- Use WARNING for unexpected situations that don't prevent operation
- Use ERROR for serious problems that prevent specific operations
- Log context information when logging errors
- Avoid logging sensitive information (passwords, tokens, etc.)
