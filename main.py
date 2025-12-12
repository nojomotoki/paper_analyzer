#!/usr/bin/env python3
"""
Scientific Paper Analyzer
Automatically fetches papers from PubMed, analyzes them using Claude API,
and generates a PDF summary report.
"""

import json
import sys
import os
import questionary
from questionary import Style

from pubmed_fetcher import PubMedFetcher
from paper_analyzer import PaperAnalyzer
from pdf_generator import PDFGenerator


# Custom style for questionary
custom_style = Style([
    ('qmark', 'fg:#673ab7 bold'),
    ('question', 'bold'),
    ('answer', 'fg:#4caf50 bold'),
    ('pointer', 'fg:#673ab7 bold'),
    ('highlighted', 'fg:#673ab7 bold'),
    ('selected', 'fg:#4caf50'),
])


def load_config(config_path: str = "config.json") -> dict:
    """Load configuration from JSON file."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(script_dir, config_path)

    if not os.path.exists(full_path):
        print(f"Error: Configuration file not found at {full_path}")
        print("Please create config.json with your Anthropic API key.")
        sys.exit(1)

    with open(full_path, 'r') as f:
        config = json.load(f)

    return config


def validate_api_key(api_key: str) -> bool:
    """Check if API key is set."""
    return api_key and api_key != "YOUR_ANTHROPIC_API_KEY_HERE"


def display_banner():
    """Display welcome banner."""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║           Scientific Paper Analyzer                           ║
║     Automatic paper discovery and analysis tool               ║
╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def select_field(config: dict) -> tuple:
    """Let user select a research field."""
    fields = config.get("fields", {})

    choices = []
    for key, value in fields.items():
        choices.append(questionary.Choice(
            title=value["name"],
            value=key
        ))

    selected = questionary.select(
        "Select a research field:",
        choices=choices,
        style=custom_style
    ).ask()

    if selected is None:
        print("\nOperation cancelled.")
        sys.exit(0)

    field_data = fields[selected]
    return field_data["name"], field_data["keywords"]


def progress_callback(current: int, total: int):
    """Display progress during paper analysis."""
    percentage = (current / total) * 100
    bar_length = 30
    filled = int(bar_length * current / total)
    bar = '█' * filled + '░' * (bar_length - filled)
    print(f"\rAnalyzing papers: [{bar}] {current}/{total} ({percentage:.0f}%)", end='', flush=True)


def main():
    """Main function to run the paper analyzer."""
    display_banner()

    # Load configuration
    print("Loading configuration...")
    config = load_config()

    # Validate API key
    api_key = config.get("anthropic_api_key", "")
    if not validate_api_key(api_key):
        print("\n⚠ Error: Anthropic API key not configured.")
        print("Please edit config.json and set your API key.")
        print("You can get an API key from: https://console.anthropic.com/")
        sys.exit(1)

    # Select field
    field_name, keywords = select_field(config)
    paper_count = config.get("default_paper_count", 10)

    print(f"\nSelected field: {field_name}")
    print(f"Keywords: {', '.join(keywords)}")
    print(f"Papers to fetch: {paper_count}")

    # Confirm
    proceed = questionary.confirm(
        "Proceed with paper search and analysis?",
        default=True,
        style=custom_style
    ).ask()

    if not proceed:
        print("Operation cancelled.")
        sys.exit(0)

    # Fetch papers
    print("\n" + "="*60)
    print("Step 1: Fetching papers from PubMed...")
    print("="*60)

    fetcher = PubMedFetcher()
    papers = fetcher.fetch_papers_by_field(keywords, max_results=paper_count)

    if not papers:
        print("No papers found. Please try different keywords or check your connection.")
        sys.exit(1)

    print(f"\nFound {len(papers)} papers:")
    for i, paper in enumerate(papers, 1):
        title = paper['title']
        if len(title) > 70:
            title = title[:67] + "..."
        print(f"  {i}. {title}")

    # Analyze papers
    print("\n" + "="*60)
    print("Step 2: Analyzing papers with Claude AI...")
    print("="*60)

    analyzer = PaperAnalyzer(api_key)
    analyzed_papers = analyzer.analyze_papers(papers, progress_callback=progress_callback)
    print()  # New line after progress bar

    if not analyzed_papers:
        print("Error: Failed to analyze papers.")
        sys.exit(1)

    print(f"\nSuccessfully analyzed {len(analyzed_papers)} papers.")

    # Generate PDF
    print("\n" + "="*60)
    print("Step 3: Generating PDF report...")
    print("="*60)

    output_dir = config.get("output_dir", "./output")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    full_output_dir = os.path.join(script_dir, output_dir)

    generator = PDFGenerator(output_dir=full_output_dir)
    pdf_path = generator.generate_pdf(analyzed_papers, field_name)

    print(f"\nPDF report generated successfully!")
    print(f"Location: {pdf_path}")

    # Summary
    print("\n" + "="*60)
    print("Summary")
    print("="*60)
    print(f"  Field: {field_name}")
    print(f"  Papers analyzed: {len(analyzed_papers)}")
    print(f"  Output file: {pdf_path}")

    print("\nDone!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)
