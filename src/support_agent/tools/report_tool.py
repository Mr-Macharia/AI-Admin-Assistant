"""Report Generation Tool for creating structured summaries"""

from crewai.tools import BaseTool
from typing import Type, Optional
from pydantic import BaseModel, Field
import json
from datetime import datetime


class ReportInput(BaseModel):
    """Input schema for report generation."""
    customer_issue: str = Field(..., description="Description of the customer's issue or inquiry")
    data_retrieved: str = Field(..., description="Information gathered from database/tools to help admin")
    admin_briefing: str = Field(..., description="Key points summarized for admin to respond to customer")
    status: str = Field(..., description="Current status: Resolved, Pending, or Requires Follow-up")
    additional_notes: Optional[str] = Field(None, description="Any additional context for admin")


class ReportTool(BaseTool):
    name: str = "Admin Report Generator"
    description: str = """Generate a structured 100-word summary report for admin support sessions.
    
    Use this tool to create professional summaries documenting customer inquiries handled by admins.
    The report follows a standard template:
    - Customer Issue: What did the customer need help with?
    - Data Retrieved: What information was gathered from the database/tools?
    - Admin Briefing: Key points for the admin to address the customer inquiry
    - Status: Current status of the inquiry (Resolved, Pending, Requires Follow-up)
    
    The tool automatically ensures the report is concise and around 100 words.
    This report helps admins maintain records of customer interactions.
    """
    args_schema: Type[BaseModel] = ReportInput

    def _run(self, customer_issue: str, data_retrieved: str, admin_briefing: str, 
             status: str, additional_notes: Optional[str] = None) -> str:
        """Generate a structured admin support report."""
        
        try:
            # Truncate and optimize content to fit ~100 words
            issue_summary = self._summarize_text(customer_issue, max_words=20)
            data_summary = self._summarize_text(data_retrieved, max_words=30)
            briefing_summary = self._summarize_text(admin_briefing, max_words=35)
            
            # Build the report
            report_sections = []
            report_sections.append(f"**Customer Issue:** {issue_summary}")
            report_sections.append(f"**Data Retrieved:** {data_summary}")
            report_sections.append(f"**Admin Briefing:** {briefing_summary}")
            report_sections.append(f"**Status:** {status}")
            
            if additional_notes:
                notes_summary = self._summarize_text(additional_notes, max_words=15)
                report_sections.append(f"**Notes:** {notes_summary}")
            
            report_text = " | ".join(report_sections)
            
            # Count words
            word_count = len(report_text.split())
            
            # Create structured output
            report_data = {
                "report": report_text,
                "word_count": word_count,
                "generated_at": datetime.now().isoformat(),
                "status": status,
                "breakdown": {
                    "customer_issue": issue_summary,
                    "data_retrieved": data_summary,
                    "admin_briefing": briefing_summary,
                    "status": status
                }
            }
            
            if additional_notes:
                report_data["breakdown"]["notes"] = notes_summary
            
            return json.dumps(report_data, indent=2)
        
        except Exception as e:
            return f"Error generating report: {str(e)}"

    def _summarize_text(self, text: str, max_words: int) -> str:
        """Summarize text to fit within word limit."""
        words = text.split()
        
        if len(words) <= max_words:
            return text
        
        # Truncate and add ellipsis
        truncated = " ".join(words[:max_words])
        
        # Try to end at a sentence boundary
        last_period = truncated.rfind('.')
        last_comma = truncated.rfind(',')
        
        if last_period > max_words * 3:  # If there's a period in the latter part
            return truncated[:last_period + 1]
        elif last_comma > max_words * 3:  # If there's a comma in the latter part
            return truncated[:last_comma] + "..."
        else:
            return truncated + "..."

    def _count_words(self, text: str) -> int:
        """Count words in text."""
        # Remove markdown formatting for accurate count
        clean_text = text.replace("**", "").replace("*", "").replace("|", "")
        return len(clean_text.split())
