"""
PDF generation for scientific paper summaries.
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from datetime import datetime
from typing import List, Dict
import os


class PDFGenerator:
    """Generates PDF reports from analyzed papers."""

    def __init__(self, output_dir: str = "./output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.styles = self._create_styles()

    def _create_styles(self) -> dict:
        """Create custom paragraph styles."""
        styles = getSampleStyleSheet()

        # Title style for main document title
        styles.add(ParagraphStyle(
            name='MainTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#1a1a2e')
        ))

        # Paper title style
        styles.add(ParagraphStyle(
            name='PaperTitle',
            parent=styles['Heading1'],
            fontSize=14,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.HexColor('#16213e'),
            leading=18
        ))

        # Section header style
        styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=styles['Heading2'],
            fontSize=11,
            spaceBefore=12,
            spaceAfter=6,
            textColor=colors.HexColor('#0f3460'),
            fontName='Helvetica-Bold'
        ))

        # Body text style (override default BodyText)
        styles['BodyText'].fontSize = 10
        styles['BodyText'].spaceBefore = 4
        styles['BodyText'].spaceAfter = 8
        styles['BodyText'].alignment = TA_JUSTIFY
        styles['BodyText'].leading = 14
        styles['BodyText'].textColor = colors.HexColor('#333333')

        # Meta info style (authors, journal, etc.)
        styles.add(ParagraphStyle(
            name='MetaInfo',
            parent=styles['Normal'],
            fontSize=9,
            spaceBefore=2,
            spaceAfter=2,
            textColor=colors.HexColor('#666666'),
            fontName='Helvetica-Oblique'
        ))

        # Question style
        styles.add(ParagraphStyle(
            name='Question',
            parent=styles['Normal'],
            fontSize=10,
            spaceBefore=4,
            spaceAfter=4,
            textColor=colors.HexColor('#e94560'),
            fontName='Helvetica-BoldOblique',
            leading=14
        ))

        # Footer style
        styles.add(ParagraphStyle(
            name='Footer',
            parent=styles['Normal'],
            fontSize=8,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#999999')
        ))

        return styles

    def generate_pdf(self, analyzed_papers: List[Dict], field_name: str) -> str:
        """
        Generate a PDF report containing all analyzed papers.

        Args:
            analyzed_papers: List of analyzed paper dictionaries
            field_name: Name of the research field

        Returns:
            Path to the generated PDF file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"paper_analysis_{field_name.lower().replace(' ', '_')}_{timestamp}.pdf"
        filepath = os.path.join(self.output_dir, filename)

        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )

        story = []

        # Main title
        story.append(Paragraph(
            f"Scientific Paper Analysis Report",
            self.styles['MainTitle']
        ))

        # Subtitle with field and date
        story.append(Paragraph(
            f"Field: {field_name}",
            self.styles['MetaInfo']
        ))
        story.append(Paragraph(
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            self.styles['MetaInfo']
        ))
        story.append(Paragraph(
            f"Total Papers: {len(analyzed_papers)}",
            self.styles['MetaInfo']
        ))

        story.append(Spacer(1, 30))

        # Table of contents
        story.append(Paragraph("Table of Contents", self.styles['SectionHeader']))
        for i, paper in enumerate(analyzed_papers, 1):
            title = paper.get('title', 'Untitled')
            # Truncate long titles
            if len(title) > 80:
                title = title[:77] + "..."
            story.append(Paragraph(
                f"{i}. {title}",
                self.styles['BodyText']
            ))

        story.append(PageBreak())

        # Add each paper
        for i, paper in enumerate(analyzed_papers, 1):
            self._add_paper_section(story, paper, i)

            # Add page break between papers (except for the last one)
            if i < len(analyzed_papers):
                story.append(PageBreak())

        # Build PDF
        doc.build(story)

        return filepath

    def _add_paper_section(self, story: list, paper: Dict, index: int):
        """Add a single paper section to the story."""

        # Paper number and title
        title = paper.get('title', 'Untitled')
        story.append(Paragraph(
            f"Paper {index}: {title}",
            self.styles['PaperTitle']
        ))

        # Meta information
        authors = paper.get('authors', [])
        if authors:
            author_str = ', '.join(authors[:5])
            if len(authors) > 5:
                author_str += ' et al.'
            story.append(Paragraph(
                f"Authors: {author_str}",
                self.styles['MetaInfo']
            ))

        journal = paper.get('journal', '')
        year = paper.get('year', '')
        if journal or year:
            story.append(Paragraph(
                f"Journal: {journal} ({year})",
                self.styles['MetaInfo']
            ))

        url = paper.get('url', '')
        if url:
            story.append(Paragraph(
                f"URL: {url}",
                self.styles['MetaInfo']
            ))

        story.append(Spacer(1, 15))

        # Topic section
        story.append(Paragraph("Topic", self.styles['SectionHeader']))
        topic = paper.get('topic', 'Not available')
        story.append(Paragraph(topic, self.styles['BodyText']))

        # Research Question section
        story.append(Paragraph("Research Question", self.styles['SectionHeader']))
        research_question = paper.get('research_question', 'Not available')
        story.append(Paragraph(research_question, self.styles['BodyText']))

        # Conclusion section
        story.append(Paragraph("Conclusion", self.styles['SectionHeader']))
        conclusion = paper.get('conclusion', 'Not available')
        story.append(Paragraph(conclusion, self.styles['BodyText']))

        # Expected Question section
        story.append(Paragraph("Expected Question", self.styles['SectionHeader']))
        expected_question = paper.get('expected_question', 'Not available')
        story.append(Paragraph(f"Q: {expected_question}", self.styles['Question']))

        # Answer section
        story.append(Paragraph("Answer", self.styles['SectionHeader']))
        answer = paper.get('answer', 'Not available')
        story.append(Paragraph(answer, self.styles['BodyText']))


def main():
    """Test the PDF generator."""
    generator = PDFGenerator()

    # Test data
    test_papers = [
        {
            "title": "Test Paper 1: A Study on Machine Learning",
            "authors": ["John Doe", "Jane Smith", "Bob Wilson"],
            "journal": "Journal of AI Research",
            "year": "2024",
            "url": "https://pubmed.ncbi.nlm.nih.gov/12345/",
            "topic": "This paper explores machine learning applications in healthcare. It focuses on neural network architectures for medical image analysis. The research contributes to the field of computational medicine.",
            "research_question": "The study investigates whether deep learning models can accurately detect early-stage cancer from medical images. It addresses the challenge of limited training data in medical applications. The researchers aim to develop a more efficient diagnostic tool.",
            "conclusion": "The proposed model achieved 95% accuracy in cancer detection. The results demonstrate the potential of AI in medical diagnostics. Further clinical validation is recommended before deployment.",
            "expected_question": "How does this model perform compared to traditional diagnostic methods used by radiologists?",
            "answer": "The model showed comparable accuracy to experienced radiologists while significantly reducing diagnosis time. However, it is recommended as a supportive tool rather than a replacement for human expertise."
        },
        {
            "title": "Test Paper 2: Advances in Genetic Engineering",
            "authors": ["Alice Johnson", "Charlie Brown"],
            "journal": "Nature Genetics",
            "year": "2024",
            "url": "https://pubmed.ncbi.nlm.nih.gov/67890/",
            "topic": "This research examines CRISPR-Cas9 applications in treating genetic disorders. It presents novel modifications to improve editing precision. The work advances the field of gene therapy.",
            "research_question": "Can modified CRISPR systems reduce off-target effects while maintaining editing efficiency? The study explores specific guide RNA modifications. It aims to make gene therapy safer for clinical applications.",
            "conclusion": "The modified CRISPR system reduced off-target effects by 80%. Editing efficiency remained above 90% in tested cell lines. These improvements bring gene therapy closer to widespread clinical use.",
            "expected_question": "What are the potential risks of using this modified CRISPR system in human patients?",
            "answer": "While off-target effects are significantly reduced, long-term monitoring is still necessary to ensure safety. Clinical trials will be essential to identify any unforeseen complications."
        }
    ]

    filepath = generator.generate_pdf(test_papers, "Biology")
    print(f"PDF generated: {filepath}")


if __name__ == "__main__":
    main()
