from setuptools import setup, find_packages

setup(
    name="pope-leo-speeches",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "requests",
        "beautifulsoup4",
    ],
    entry_points={
        "console_scripts": [
            "pope-leo-speeches=cli.main:main",
        ],
    },
)
