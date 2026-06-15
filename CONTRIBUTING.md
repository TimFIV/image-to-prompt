# Contributing to Image-to-Prompt

Thank you for your interest in contributing!

## How to Contribute

### Reporting Bugs

1. Check existing [Issues](../../issues) first
2. Create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable
   - Your environment (Windows version, Python version)

### Suggesting Features

1. Open an issue with the `enhancement` label
2. Describe the feature and its use case
3. Explain why it would be useful

### Submitting Code

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Run tests: `python -m pytest tests/ -v`
5. Commit with a clear message
6. Push and create a Pull Request

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/image-to-prompt.git
cd image-to-prompt

# Install dependencies
pip install -r requirements.txt

# Run
python main.py

# Run tests
python -m pytest tests/ -v
```

## Code Style

- Follow existing code patterns
- Keep functions focused and small
- Add docstrings for complex functions
- Use type hints where appropriate

## Pull Request Guidelines

- Keep PRs focused on a single change
- Update README if adding new features
- Add tests for new functionality
- Ensure all tests pass before submitting

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
