from setuptools import setup, find_packages
import os
from pathlib import Path
import shutil

# Note: Most configuration is now in pyproject.toml
# This setup.py is kept for backwards compatibility


CONTENT_FOLDERS = [
    "html_content",
    "cleaned_html",
    "markdown_content",
    "extracted_content",
    "screenshots",
]


def ensure_cache_structure() -> None:
    base_dir = os.getenv("CRAWL4_AI_BASE_DIRECTORY")
    crawl4ai_folder = Path(base_dir) if base_dir else Path.home()
    crawl4ai_folder = crawl4ai_folder / ".crawl4ai"
    cache_folder = crawl4ai_folder / "cache"

    if cache_folder.exists():
        shutil.rmtree(cache_folder)

    crawl4ai_folder.mkdir(exist_ok=True)
    cache_folder.mkdir(exist_ok=True)
    for folder in CONTENT_FOLDERS:
        (crawl4ai_folder / folder).mkdir(exist_ok=True)


def read_version(version_file: Path) -> str:
    version = "0.0.0"
    try:
        with version_file.open() as f:
            for line in f:
                if line.startswith("__version__"):
                    version = line.split("=")[1].strip().strip("\"'")
                    break
    except OSError:
        pass
    return version


def read_long_description(readme_file: Path) -> str:
    try:
        return readme_file.read_text(encoding="utf-8")
    except OSError:
        return ""


def main() -> None:
    ensure_cache_structure()

    here = Path(__file__).resolve().parent
    version = read_version(here / "crawl4ai" / "__version__.py")
    long_description = read_long_description(here / "README.md")

    setup(
        name="Crawl4AI",
        version=version,
        description="Crawl4AI: Open-source LLM Friendly Web Crawler & scraper",
        long_description=long_description,
        long_description_content_type="text/markdown",
        url="https://github.com/unclecode/crawl4ai",
        author="Unclecode",
        author_email="unclecode@kidocode.com",
        packages=find_packages(),
        package_data={"crawl4ai": ["js_snippet/*.js"]},
        classifiers=[
            "Development Status :: 3 - Alpha",
            "Intended Audience :: Developers",
            "Programming Language :: Python :: 3",
            "Programming Language :: Python :: 3.9",
            "Programming Language :: Python :: 3.10",
            "Programming Language :: Python :: 3.11",
            "Programming Language :: Python :: 3.12",
            "Programming Language :: Python :: 3.13",
        ],
        python_requires=">=3.9",
    )


if __name__ == "__main__":
    main()
