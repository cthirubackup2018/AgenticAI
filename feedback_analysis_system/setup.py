"""
Setup script for the Feedback Analysis System.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

setup(
    name="feedback-analysis-system",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Intelligent User Feedback Analysis and Action System using CrewAI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/feedback-analysis-system",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "crewai>=0.28.8",
        "langchain>=0.1.20",
        "langchain-openai>=0.1.7",
        "openai>=1.30.1",
        "pandas>=2.2.2",
        "numpy>=1.26.4",
        "streamlit>=1.34.0",
        "plotly>=5.22.0",
        "pyyaml>=6.0.1",
        "python-dotenv>=1.0.1",
        "requests>=2.31.0",
        "python-dateutil>=2.9.0",
    ],
    extras_require={
        "dev": [
            "pytest>=8.2.0",
            "pytest-cov>=5.0.0",
            "pytest-mock>=3.14.0",
            "black>=24.4.2",
            "flake8>=7.0.0",
            "mypy>=1.10.0",
            "isort>=5.13.2",
        ],
    },
    entry_points={
        "console_scripts": [
            "feedback-analysis=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.yaml", "*.yml"],
    },
)

