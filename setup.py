"""
Setup script for Semantic Desktop Organizer (SDO)
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="semantic-desktop-organizer",
    version="1.0.0",
    author="SDO Team",
    description="Privacy-first local file organization using Generative AI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Office/Business",
        "Topic :: System :: Filesystems",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "watchdog>=4.0.0",
        "python-dotenv>=1.0.0",
        "PyPDF2>=3.0.1",
        "python-docx>=1.1.0",
        "ollama>=0.1.6",
        "sentence-transformers>=2.3.1",
        "faiss-cpu>=1.7.4",
        "numpy>=1.24.3",
        "colorama>=0.4.6",
        "python-dateutil>=2.8.2",
    ],
    entry_points={
        "console_scripts": [
            "sdo=sdo.cli:main",
        ],
    },
)
