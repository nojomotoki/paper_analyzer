# Scientific Paper Analyzer

Automatically fetch scientific papers from PubMed, analyze them, and generate a PDF summary report.

## Features

- Fetches papers from PubMed/PMC database
- Supports 4 research fields:
  - Medicine & Healthcare
  - Biology & Biotechnology
  - Chemistry
  - Pharmacy & Pharmacology
- Generates structured analysis for each paper:
  - **Topic**: 3 sentences describing the research area
  - **Research Question**: 3 sentences explaining the problem addressed
  - **Conclusion**: 3 sentences summarizing findings
  - **Expected Question**: 1 question about results/conclusions
  - **Answer**: 2 sentences answering the question
- Outputs all papers into a single PDF report (all in English)

## Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/paper_analyzer.git
cd paper_analyzer

# Install dependencies
pip install -r requirements.txt
```

## Configuration

1. Copy the example config file:
```bash
cp config.example.json config.json
```

2. Edit `config.json` and add your Anthropic API key:
```json
{
    "anthropic_api_key": "YOUR_API_KEY_HERE"
}
```

You can get an API key from: https://console.anthropic.com/

## Usage

```bash
python main.py
```

The interactive CLI will guide you through:
1. Select a research field
2. Confirm to proceed
3. Papers are automatically fetched, analyzed, and compiled into a PDF

The PDF report will be saved in the `output/` directory.

## Output Example

The generated PDF includes:
- Table of contents
- For each paper:
  - Title, Authors, Journal, Year, URL
  - Topic (3 sentences)
  - Research Question (3 sentences)
  - Conclusion (3 sentences)
  - Expected Question (1 question)
  - Answer (2 sentences)

## Requirements

- Python 3.8+
- Anthropic API key (for Claude AI analysis)

## License

MIT License
