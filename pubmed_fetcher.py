"""
PubMed API integration for fetching scientific papers.
"""

import requests
import xml.etree.ElementTree as ET
from typing import List, Dict, Optional
import time


class PubMedFetcher:
    """Fetches papers from PubMed/PMC using the E-utilities API."""

    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

    def __init__(self):
        self.session = requests.Session()

    def search_papers(self, query: str, max_results: int = 10) -> List[str]:
        """
        Search PubMed for papers matching the query.
        Returns a list of PMIDs.
        """
        search_url = f"{self.BASE_URL}/esearch.fcgi"
        params = {
            "db": "pubmed",
            "term": query,
            "retmax": max_results,
            "sort": "relevance",
            "retmode": "json"
        }

        response = self.session.get(search_url, params=params)
        response.raise_for_status()

        data = response.json()
        pmids = data.get("esearchresult", {}).get("idlist", [])
        return pmids

    def fetch_paper_details(self, pmids: List[str]) -> List[Dict]:
        """
        Fetch detailed information for a list of PMIDs.
        Returns a list of paper dictionaries.
        """
        if not pmids:
            return []

        fetch_url = f"{self.BASE_URL}/efetch.fcgi"
        params = {
            "db": "pubmed",
            "id": ",".join(pmids),
            "rettype": "abstract",
            "retmode": "xml"
        }

        response = self.session.get(fetch_url, params=params)
        response.raise_for_status()

        papers = self._parse_pubmed_xml(response.text)
        return papers

    def _parse_pubmed_xml(self, xml_text: str) -> List[Dict]:
        """Parse PubMed XML response and extract paper information."""
        papers = []
        root = ET.fromstring(xml_text)

        for article in root.findall(".//PubmedArticle"):
            paper = self._extract_article_info(article)
            if paper:
                papers.append(paper)

        return papers

    def _extract_article_info(self, article: ET.Element) -> Optional[Dict]:
        """Extract information from a single PubMed article XML element."""
        try:
            medline = article.find(".//MedlineCitation")
            if medline is None:
                return None

            # Extract PMID
            pmid_elem = medline.find(".//PMID")
            pmid = pmid_elem.text if pmid_elem is not None else ""

            # Extract title
            title_elem = medline.find(".//ArticleTitle")
            title = title_elem.text if title_elem is not None else "No title available"

            # Extract abstract
            abstract_parts = []
            abstract_elem = medline.find(".//Abstract")
            if abstract_elem is not None:
                for abstract_text in abstract_elem.findall(".//AbstractText"):
                    label = abstract_text.get("Label", "")
                    text = abstract_text.text or ""
                    if label:
                        abstract_parts.append(f"{label}: {text}")
                    else:
                        abstract_parts.append(text)
            abstract = " ".join(abstract_parts) if abstract_parts else "No abstract available"

            # Extract authors
            authors = []
            author_list = medline.find(".//AuthorList")
            if author_list is not None:
                for author in author_list.findall(".//Author"):
                    lastname = author.find("LastName")
                    forename = author.find("ForeName")
                    if lastname is not None and forename is not None:
                        authors.append(f"{forename.text} {lastname.text}")
                    elif lastname is not None:
                        authors.append(lastname.text)

            # Extract journal info
            journal_elem = medline.find(".//Journal/Title")
            journal = journal_elem.text if journal_elem is not None else ""

            # Extract publication date
            pub_date = medline.find(".//PubDate")
            year = ""
            if pub_date is not None:
                year_elem = pub_date.find("Year")
                year = year_elem.text if year_elem is not None else ""

            # Extract keywords
            keywords = []
            keyword_list = medline.find(".//KeywordList")
            if keyword_list is not None:
                for keyword in keyword_list.findall(".//Keyword"):
                    if keyword.text:
                        keywords.append(keyword.text)

            # Extract MeSH terms
            mesh_terms = []
            mesh_list = medline.find(".//MeshHeadingList")
            if mesh_list is not None:
                for mesh in mesh_list.findall(".//MeshHeading/DescriptorName"):
                    if mesh.text:
                        mesh_terms.append(mesh.text)

            return {
                "pmid": pmid,
                "title": title,
                "abstract": abstract,
                "authors": authors,
                "journal": journal,
                "year": year,
                "keywords": keywords,
                "mesh_terms": mesh_terms,
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
            }

        except Exception as e:
            print(f"Error parsing article: {e}")
            return None

    def fetch_papers_by_field(self, field_keywords: List[str], max_results: int = 10) -> List[Dict]:
        """
        Fetch papers based on field keywords.
        Combines keywords into a search query.
        """
        # Build query with OR between keywords
        query = " OR ".join([f'("{kw}"[Title/Abstract])' for kw in field_keywords])

        # Add filter for recent papers with full text available
        query += " AND (free full text[filter])"

        pmids = self.search_papers(query, max_results)

        if not pmids:
            # Try without free full text filter if no results
            query = " OR ".join([f'("{kw}"[Title/Abstract])' for kw in field_keywords])
            pmids = self.search_papers(query, max_results)

        # Small delay to respect API rate limits
        time.sleep(0.5)

        papers = self.fetch_paper_details(pmids)
        return papers


def main():
    """Test the PubMed fetcher."""
    fetcher = PubMedFetcher()

    # Test search
    keywords = ["molecular biology", "genetics"]
    papers = fetcher.fetch_papers_by_field(keywords, max_results=3)

    for paper in papers:
        print(f"\nTitle: {paper['title']}")
        print(f"Authors: {', '.join(paper['authors'][:3])}...")
        print(f"Journal: {paper['journal']}")
        print(f"Year: {paper['year']}")
        print(f"Abstract: {paper['abstract'][:200]}...")
        print("-" * 50)


if __name__ == "__main__":
    main()
