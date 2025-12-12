"""
Claude API integration for analyzing scientific papers.
"""

import anthropic
from typing import Dict, Optional
import json


class PaperAnalyzer:
    """Analyzes scientific papers using Claude API."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-20250514"

    def analyze_paper(self, paper: Dict) -> Optional[Dict]:
        """
        Analyze a paper and generate structured output.

        Output format:
        - Topic: 3 sentences in English
        - Research Question: 3 sentences in English
        - Conclusion: 3 sentences in English
        - Expected Question: 1 question about results/conclusions
        - Answer: 2 sentences in English
        """
        title = paper.get("title", "")
        abstract = paper.get("abstract", "")
        keywords = paper.get("keywords", [])
        mesh_terms = paper.get("mesh_terms", [])

        prompt = f"""Analyze the following scientific paper and provide a structured summary in English.

PAPER INFORMATION:
Title: {title}

Abstract: {abstract}

Keywords: {', '.join(keywords) if keywords else 'Not available'}

MeSH Terms: {', '.join(mesh_terms) if mesh_terms else 'Not available'}

Please provide the following in JSON format:

1. "topic": Write exactly 3 sentences describing the main topic and field of this research. Be specific about what area of science this paper contributes to.

2. "research_question": Write exactly 3 sentences explaining the research question or hypothesis that this paper addresses. What problem are the researchers trying to solve?

3. "conclusion": Write exactly 3 sentences summarizing the main conclusions and findings of this research. What did the researchers discover or conclude?

4. "expected_question": Write 1 question that someone might ask about the results or conclusions of this paper. This should be a thoughtful question about the implications, methodology, or interpretation of the findings.

5. "answer": Write exactly 2 sentences answering the expected question you created.

IMPORTANT:
- All text must be in English
- Follow the exact sentence counts specified
- Be concise but informative
- Base your analysis only on the provided information
- Return valid JSON format

Return ONLY the JSON object with no additional text."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract the text response
            response_text = response.content[0].text

            # Parse JSON from response
            # Handle potential markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]

            analysis = json.loads(response_text.strip())

            return {
                "title": title,
                "pmid": paper.get("pmid", ""),
                "url": paper.get("url", ""),
                "authors": paper.get("authors", []),
                "journal": paper.get("journal", ""),
                "year": paper.get("year", ""),
                "topic": analysis.get("topic", ""),
                "research_question": analysis.get("research_question", ""),
                "conclusion": analysis.get("conclusion", ""),
                "expected_question": analysis.get("expected_question", ""),
                "answer": analysis.get("answer", "")
            }

        except json.JSONDecodeError as e:
            print(f"Error parsing JSON response for paper '{title}': {e}")
            return None
        except anthropic.APIError as e:
            print(f"API error analyzing paper '{title}': {e}")
            return None
        except Exception as e:
            print(f"Error analyzing paper '{title}': {e}")
            return None

    def analyze_papers(self, papers: list, progress_callback=None) -> list:
        """
        Analyze multiple papers.

        Args:
            papers: List of paper dictionaries
            progress_callback: Optional callback function(current, total)

        Returns:
            List of analyzed paper dictionaries
        """
        analyzed = []
        total = len(papers)

        for i, paper in enumerate(papers):
            if progress_callback:
                progress_callback(i + 1, total)

            result = self.analyze_paper(paper)
            if result:
                analyzed.append(result)

        return analyzed


def main():
    """Test the paper analyzer."""
    # This is just for testing - actual key should come from config
    import os
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")

    if not api_key:
        print("Please set ANTHROPIC_API_KEY environment variable")
        return

    analyzer = PaperAnalyzer(api_key)

    # Test with a sample paper
    test_paper = {
        "title": "Sample Paper Title",
        "abstract": "This is a sample abstract for testing purposes.",
        "pmid": "12345",
        "url": "https://pubmed.ncbi.nlm.nih.gov/12345/",
        "authors": ["John Doe", "Jane Smith"],
        "journal": "Test Journal",
        "year": "2024",
        "keywords": ["test", "sample"],
        "mesh_terms": ["Research", "Testing"]
    }

    result = analyzer.analyze_paper(test_paper)
    if result:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
