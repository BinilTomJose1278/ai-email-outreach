"""
Setup script for AI-Powered Email Outreach System
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="ai-email-outreach",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="AI-Powered Email Outreach System with Microsoft Outlook and Google Sheets Integration",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ai-email-outreach",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Office/Business",
        "Topic :: Communications :: Email",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-mock>=3.12.0",
            "black>=23.11.0",
            "flake8>=6.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "ai-email-outreach=app:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["templates/*", "static/*", "*.html", "*.css", "*.js"],
    },
    keywords="email, outreach, ai, automation, microsoft, outlook, google, sheets, crm, sales",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/ai-email-outreach/issues",
        "Source": "https://github.com/yourusername/ai-email-outreach",
        "Documentation": "https://github.com/yourusername/ai-email-outreach#readme",
    },
)
