"""
Lab 2: Calculator Tool
Performs mathematical calculations safely using AST parsing.
"""

import ast
import operator
from typing import Dict, Any
from .base_tool import BaseTool, ToolResult

class CalculatorTool(BaseTool):
    """Tool for performing mathematical calculations safely."""
    
    def __init__(self):
        """Initialize calculator tool with safe operators."""
        super().__init__(
            name="calculator",
            description="Perform mathematical calculations and solve math problems"
        )
        
        # Safe operators for evaluation - prevents code injection
        self.operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.USub: operator.neg,
        }
    
    def get_schema(self) -> Dict[str, Any]:
        """Return the JSON schema for this tool."""
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to calculate (e.g., '2 + 3 * 4', '(10 + 5) / 3', '2**8')"
                }
            },
            "required": ["expression"]
        }
    
    def _evaluate(self, node):
        """Safely evaluate mathematical expression using AST."""
        if isinstance(node, ast.Constant):  # Python 3.8+
            return node.value
        elif isinstance(node, ast.Num):  # Python < 3.8 compatibility
            return node.n
        elif isinstance(node, ast.BinOp):
            left_val = self._evaluate(node.left)
            right_val = self._evaluate(node.right)
            return self.operators[type(node.op)](left_val, right_val)
        elif isinstance(node, ast.UnaryOp):
            operand_val = self._evaluate(node.operand)
            return self.operators[type(node.op)](operand_val)
        else:
            raise TypeError(f"Unsupported operation: {type(node).__name__}")
    
    async def execute(self, expression: str) -> ToolResult:
        """Execute calculation safely."""
        try:
            # Clean the expression
            expression = expression.strip()
            
            # Parse and evaluate safely using AST
            node = ast.parse(expression, mode='eval')
            result = self._evaluate(node.body)
            
            # Format result nicely
            if isinstance(result, float):
                # Round to reasonable precision for display
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10)
            
            return ToolResult(
                success=True,
                data={
                    "expression": expression,
                    "result": result,
                    "formatted_result": f"{expression} = {result}",
                    "result_type": type(result).__name__
                }
            )
            
        except ZeroDivisionError:
            return ToolResult(
                success=False,
                error="Division by zero is not allowed"
            )
        except (SyntaxError, ValueError) as e:
            return ToolResult(
                success=False,
                error=f"Invalid mathematical expression: {str(e)}"
            )
        except TypeError as e:
            return ToolResult(
                success=False,
                error=f"Unsupported mathematical operation: {str(e)}"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Calculation failed: {str(e)}"
            )
            