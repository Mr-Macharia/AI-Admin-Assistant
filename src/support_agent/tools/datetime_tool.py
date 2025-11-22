"""DateTime Tool for date and time operations"""

from crewai.tools import BaseTool
from typing import Type, Optional
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
import json


class DateTimeInput(BaseModel):
    """Input schema for DateTime operations."""
    operation: str = Field(
        ...,
        description="Operation to perform: 'current_datetime', 'date_difference', 'estimate_delivery', 'format_date', 'add_business_days'"
    )
    date1: Optional[str] = Field(None, description="First date in ISO format (YYYY-MM-DD or YYYY-MM-DD HH:MM:SS)")
    date2: Optional[str] = Field(None, description="Second date in ISO format (for date_difference)")
    days: Optional[int] = Field(None, description="Number of days (for estimate_delivery or add_business_days)")
    format_string: Optional[str] = Field(None, description="Format string for date formatting (e.g., '%B %d, %Y')")


class DateTimeTool(BaseTool):
    name: str = "DateTime Operations"
    description: str = """Performs date and time operations including:
    - current_datetime: Get current date and time
    - date_difference: Calculate difference between two dates (in days)
    - estimate_delivery: Estimate delivery date (2-7 business days from order date)
    - format_date: Format a date string
    - add_business_days: Add business days to a date (excludes weekends)
    
    Use this tool when you need to work with dates, calculate delivery times, or check order timelines.
    """
    args_schema: Type[BaseModel] = DateTimeInput

    def _run(self, operation: str, date1: Optional[str] = None, date2: Optional[str] = None, 
             days: Optional[int] = None, format_string: Optional[str] = None) -> str:
        """Execute datetime operations."""
        try:
            if operation == "current_datetime":
                return self._get_current_datetime()
            
            elif operation == "date_difference":
                if not date1 or not date2:
                    return "Error: Both date1 and date2 are required for date_difference operation"
                return self._calculate_date_difference(date1, date2)
            
            elif operation == "estimate_delivery":
                if not date1:
                    date1 = datetime.now().isoformat()
                if not days:
                    days = 5  # Default 5 business days
                return self._estimate_delivery(date1, days)
            
            elif operation == "format_date":
                if not date1:
                    return "Error: date1 is required for format_date operation"
                return self._format_date(date1, format_string)
            
            elif operation == "add_business_days":
                if not date1 or not days:
                    return "Error: Both date1 and days are required for add_business_days operation"
                return self._add_business_days(date1, days)
            
            else:
                return f"Error: Unknown operation '{operation}'. Available operations: current_datetime, date_difference, estimate_delivery, format_date, add_business_days"
        
        except Exception as e:
            return f"Error performing datetime operation: {str(e)}"

    def _get_current_datetime(self) -> str:
        """Get current date and time."""
        now = datetime.now()
        return json.dumps({
            "datetime": now.isoformat(),
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "formatted": now.strftime("%B %d, %Y at %I:%M %p"),
            "day_of_week": now.strftime("%A")
        }, indent=2)

    def _calculate_date_difference(self, date1: str, date2: str) -> str:
        """Calculate difference between two dates."""
        dt1 = self._parse_date(date1)
        dt2 = self._parse_date(date2)
        
        difference = abs((dt2 - dt1).days)
        direction = "ago" if dt1 > dt2 else "from now"
        
        if dt1 == dt2:
            direction = "same day"
        
        return json.dumps({
            "difference_in_days": difference,
            "direction": direction,
            "date1": dt1.strftime("%Y-%m-%d"),
            "date2": dt2.strftime("%Y-%m-%d"),
            "summary": f"{difference} days {direction}"
        }, indent=2)

    def _estimate_delivery(self, order_date: str, business_days: int = 5) -> str:
        """Estimate delivery date based on order date and business days."""
        order_dt = self._parse_date(order_date)
        
        # Add business days (excluding weekends)
        delivery_dt = self._add_business_days_calc(order_dt, business_days)
        
        # Calculate total calendar days
        total_days = (delivery_dt - order_dt).days
        
        return json.dumps({
            "order_date": order_dt.strftime("%Y-%m-%d"),
            "estimated_delivery": delivery_dt.strftime("%Y-%m-%d"),
            "business_days": business_days,
            "total_calendar_days": total_days,
            "delivery_day": delivery_dt.strftime("%A, %B %d, %Y"),
            "is_future": delivery_dt > datetime.now()
        }, indent=2)

    def _format_date(self, date_str: str, format_string: Optional[str] = None) -> str:
        """Format a date string."""
        dt = self._parse_date(date_str)
        
        if not format_string:
            format_string = "%B %d, %Y"
        
        try:
            formatted = dt.strftime(format_string)
            return json.dumps({
                "original": date_str,
                "formatted": formatted,
                "format_used": format_string
            }, indent=2)
        except Exception as e:
            return f"Error formatting date: {str(e)}"

    def _add_business_days(self, date_str: str, days: int) -> str:
        """Add business days to a date."""
        start_dt = self._parse_date(date_str)
        result_dt = self._add_business_days_calc(start_dt, days)
        
        return json.dumps({
            "start_date": start_dt.strftime("%Y-%m-%d"),
            "business_days_added": days,
            "result_date": result_dt.strftime("%Y-%m-%d"),
            "result_formatted": result_dt.strftime("%A, %B %d, %Y")
        }, indent=2)

    def _add_business_days_calc(self, start_date: datetime, business_days: int) -> datetime:
        """Calculate date after adding business days (excluding weekends)."""
        current_date = start_date
        days_added = 0
        
        while days_added < business_days:
            current_date += timedelta(days=1)
            # Check if it's a weekday (Monday=0, Sunday=6)
            if current_date.weekday() < 5:  # Monday to Friday
                days_added += 1
        
        return current_date

    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string in various formats."""
        # Try different date formats
        formats = [
            "%Y-%m-%d",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M:%S.%f",
            "%m/%d/%Y",
            "%d/%m/%Y",
            "%B %d, %Y",
            "%Y-%m-%d %H:%M:%S.%f"
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        # If all formats fail, try ISO format
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except:
            raise ValueError(f"Unable to parse date: {date_str}. Please use YYYY-MM-DD format.")
