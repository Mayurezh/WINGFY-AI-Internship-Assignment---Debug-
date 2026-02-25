## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()
import re

try:
    # crewai_tools may be installed under a different package name depending on environment
    from crewai_tools import tools  # type: ignore
    from crewai_tools.tools.serper_dev_tool import SerperDevTool  # type: ignore
    search_tool = SerperDevTool()
except Exception:
    # Fall back to a placeholder; initialization will raise a clear error when used if missing
    search_tool = None


## Creating custom pdf reader tool
class FinancialDocumentTool:
    @staticmethod
    async def read_data_tool(path: str = 'data/sample.pdf') -> str:
        """Tool to read data from a pdf file from a path.

        Tries multiple loaders (langchain's PyPDFLoader, then pypdf) and returns combined text.
        If no PDF loader is available, raises a RuntimeError with instructions.
        """

        # Try langchain's PyPDFLoader first
        try:
            from langchain.document_loaders import PyPDFLoader
            loader = PyPDFLoader(path)
            docs = loader.load()
            pages = [d.page_content for d in docs]
        except Exception:
            # Fallback to pypdf / PyPDF2 style reader
            try:
                try:
                    # pypdf
                    from pypdf import PdfReader
                except Exception:
                    from PyPDF2 import PdfReader

                reader = PdfReader(path)
                pages = []
                for page in reader.pages:
                    # page.extract_text may be None
                    txt = page.extract_text() or ""
                    pages.append(txt)
            except Exception as e:
                raise RuntimeError(
                    "No suitable PDF loader available. Install 'langchain' or 'pypdf' (pypdf/PyPDF2)."
                ) from e

        # Clean and normalize whitespace
        full_report = []
        for content in pages:
            # Replace multiple blank lines with a single newline
            content = re.sub(r"\n{2,}", "\n", content)
            full_report.append(content.strip())

        return "\n".join([p for p in full_report if p])


## Creating Investment Analysis Tool
class InvestmentTool:
    @staticmethod
    async def analyze_investment_tool(financial_document_data: str) -> str:
        # Process and analyze the financial document data
        processed_data = financial_document_data

        # Remove duplicate spaces
        processed_data = re.sub(r" {2,}", " ", processed_data)

        # TODO: Implement actual investment analysis logic here
        return "Investment analysis functionality to be implemented"


## Creating Risk Assessment Tool
class RiskTool:
    @staticmethod
    async def create_risk_assessment_tool(financial_document_data: str) -> str:
        # TODO: Implement risk assessment logic here
        return "Risk assessment functionality to be implemented"