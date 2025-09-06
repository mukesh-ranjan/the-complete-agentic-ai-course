"""
Lab 07: Web Search Tool
Provides web search capabilities using the Serper API.
"""

import requests
from typing import Dict, Any
from .base_tool import BaseTool, ToolResult

class WebSearchTool(BaseTool):
    """Tool for searching the web using Serper API."""
    
    def __init__(self):
        """Initialize web search tool."""
        super().__init__(
            name="web_search",
            description="Search the web for current information and answer questions"
        )
        # Import here to avoid circular imports
        from utils.config import Config
        self.api_key = Config.SERPER_API_KEY
    
    def get_schema(self) -> Dict[str, Any]:
        """Return the JSON schema for this tool."""
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to find information"
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of search results to return (default: 5)",
                    "default": 5
                }
            },
            "required": ["query"]
        }
    
    async def execute(self, query: str, num_results: int = 5) -> ToolResult:
        """Execute web search."""
        if not self.api_key:
            return ToolResult(
                success=False,
                error="Serper API key not configured. Please add SERPER_API_KEY to your .env file."
            )
        
        try:
            url = "https://google.serper.dev/search"
            headers = {
                "X-API-KEY": self.api_key,
                "Content-Type": "application/json"
            }
            
            payload = {
                "q": query,
                "num": num_results
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Format results for better readability
            results = []
            for result in data.get("organic", []):
                results.append({
                    "title": result.get("title"),
                    "snippet": result.get("snippet"),
                    "url": result.get("link")
                })
            
            # Add answer box if available
            answer_box = data.get("answerBox", {})
            
            return ToolResult(
                success=True,
                data={
                    "query": query,
                    "results": results,
                    "answer_box": answer_box,
                    "total_results": len(results)
                },
                metadata={
                    "search_time": data.get("searchInformation", {}).get("searchTime"),
                    "total_available": data.get("searchInformation", {}).get("totalResults")
                }
            )
            
        except requests.exceptions.Timeout:
            return ToolResult(
                success=False,
                error="Search request timed out. Please try again."
            )
        except requests.exceptions.RequestException as e:
            return ToolResult(
                success=False,
                error=f"Search request failed: {str(e)}"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Unexpected error during web search: {str(e)}"
            )
