"""Perplexity Search Tool for external knowledge queries"""

from crewai.tools import BaseTool
from typing import Type, Optional
from pydantic import BaseModel, Field
import os
import requests
import json


class PerplexityInput(BaseModel):
    """Input schema for Perplexity search."""
    query: str = Field(..., description="The search query to send to Perplexity API")


class PerplexityTool(BaseTool):
    name: str = "Perplexity Search"
    description: str = """Search for information using Perplexity AI.
    
    Use this tool when you need to:
    - Find information not available in the database
    - Research shipping policies, return policies, or company procedures
    - Get general knowledge about products, industries, or topics
    - Answer questions that require external knowledge
    
    The tool will return relevant information from web sources.
    """
    args_schema: Type[BaseModel] = PerplexityInput

    def _run(self, query: str) -> str:
        """Execute Perplexity search."""
        api_key = os.getenv("PERPLEXITY_API_KEY")
        
        if not api_key or api_key == "your_perplexity_api_key_here":
            return self._mock_response(query)
        
        try:
            return self._call_perplexity_api(query, api_key)
        except Exception as e:
            return f"Error calling Perplexity API: {str(e)}\n\nFalling back to mock response:\n{self._mock_response(query)}"

    def _call_perplexity_api(self, query: str, api_key: str) -> str:
        """Call the actual Perplexity API."""
        url = "https://api.perplexity.ai/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "sonar",
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helpful assistant providing accurate information for customer support purposes."
                },
                {
                    "role": "user",
                    "content": query
                }
            ],
            "temperature": 0.2,
            "max_tokens": 500
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        answer = data['choices'][0]['message']['content']
        
        return json.dumps({
            "query": query,
            "answer": answer,
            "source": "Perplexity AI"
        }, indent=2)

    def _mock_response(self, query: str) -> str:
        """Provide a mock response when API key is not configured."""
        mock_responses = {
            "shipping": "Standard shipping typically takes 3-7 business days. Express shipping is available for 1-2 day delivery. Free shipping is offered on orders over $50.",
            "return": "Our return policy allows returns within 30 days of purchase. Items must be unused and in original packaging. Refunds are processed within 5-7 business days.",
            "warranty": "Most products come with a 1-year manufacturer's warranty. Extended warranty options are available at checkout.",
            "electronics": "Electronics should be handled with care. Always read the user manual before use. Keep away from water and extreme temperatures.",
            "policy": "Please refer to our official policy documents. For specific inquiries, contact customer support directly."
        }
        
        # Simple keyword matching for mock responses
        query_lower = query.lower()
        for keyword, response in mock_responses.items():
            if keyword in query_lower:
                return json.dumps({
                    "query": query,
                    "answer": response,
                    "source": "Mock Response (Perplexity API key not configured)",
                    "note": "To use real Perplexity search, please add your API key to the .env file"
                }, indent=2)
        
        # Default response
        return json.dumps({
            "query": query,
            "answer": "I don't have specific information about this topic in my knowledge base. For accurate information, please configure the Perplexity API key or consult official documentation.",
            "source": "Mock Response (Perplexity API key not configured)",
            "note": "To use real Perplexity search, please add your API key to the .env file"
        }, indent=2)
