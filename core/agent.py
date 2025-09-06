import json
import asyncio
from typing import List, Dict, Any, Optional
from openai import OpenAI, AsyncOpenAI

# Import our custom modules
from .memory import ConversationMemory
from .prompts import get_system_prompt
from tools.base_tool import BaseTool, ToolResult
from utils.config import Config

class PersonalAssistantAgent:
    
    def __init__(self):
        Config.validate()
        
        try:
            self.client = AsyncOpenAI(api_key=Config.OPENAI_API_KEY)
        except Exception:
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
            self._is_async = False
        else:
            self._is_async = True
        
        self.memory = ConversationMemory()
        self.tools: Dict[str, BaseTool] = {}
        self.memory.add_message("system", get_system_prompt())
        
        self.model = Config.OPENAI_MODEL
        self.max_iterations = 5
        self.temperature = 0.7
        self.max_tokens = 1000
        
        if Config.DEBUG_MODE:
            print(f"� Agent initialized with model: {self.model}")
    
    def register_tool(self, tool: BaseTool):
        self.tools[tool.name] = tool
        if Config.DEBUG_MODE:
            print(f"� Registered tool: {tool.name}")
    
    def get_function_definitions(self) -> List[Dict[str, Any]]:
        return [tool.get_function_definition() for tool in self.tools.values()]
    
    def get_available_tools(self) -> List[str]:
        return list(self.tools.keys())
    
    async def process_message(self, user_message: str) -> str:
        self.memory.add_message("user", user_message)
        
        if Config.DEBUG_MODE:
            print(f"� Processing: {user_message[:50]}...")
        
        iteration = 0
        
        while iteration < self.max_iterations:
            iteration += 1
            
            if Config.DEBUG_MODE:
                print(f"� Iteration {iteration}")
            
            try:
                messages = self.memory.get_messages()
                tools = self.get_function_definitions() if self.tools else None
                
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=tools,
                    tool_choice="auto" if tools else None,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                
                message = response.choices[0].message
                
                if message.tool_calls:
                    if Config.DEBUG_MODE:
                        print(f"�️ Tool calls requested: {len(message.tool_calls)}")
                    
                    tool_calls_data = []
                    for call in message.tool_calls:
                        tool_calls_data.append({
                            "id": call.id,
                            "type": "function",
                            "function": {
                                "name": call.function.name,
                                "arguments": call.function.arguments
                            }
                        })
                    
                    self.memory.add_message(
                        "assistant", 
                        message.content or "",
                        {"tool_calls": tool_calls_data}
                    )
                    
                    for tool_call in message.tool_calls:
                        result = await self._execute_tool_call(tool_call)
                        
                        tool_content = json.dumps(result.dict()) if result.success else result.error
                        self.memory.add_message(
                            "tool",
                            tool_content,
                            {
                                "tool_call_id": tool_call.id, 
                                "tool_name": tool_call.function.name,
                                "success": result.success
                            }
                        )
                    
                    continue
                
                else:
                    final_response = message.content or "I apologize, but I couldn't generate a response."
                    self.memory.add_message("assistant", final_response)
                    
                    if Config.DEBUG_MODE:
                        print(f"✅ Final response generated")
                    
                    return final_response
                    
            except Exception as e:
                error_msg = f"I encountered an error while processing your request: {str(e)}"
                self.memory.add_message("assistant", error_msg)
                
                if Config.DEBUG_MODE:
                    print(f"❌ Error in iteration {iteration}: {str(e)}")
                
                return error_msg
        
        timeout_msg = "I've reached my processing limit for this request. Please try rephrasing your question or breaking it into smaller parts."
        self.memory.add_message("assistant", timeout_msg)
        
        if Config.DEBUG_MODE:
            print(f"⏱️ Max iterations ({self.max_iterations}) reached")
        
        return timeout_msg
    
    async def _execute_tool_call(self, tool_call) -> ToolResult:
        tool_name = tool_call.function.name
        
        if Config.DEBUG_MODE:
            print(f"� Executing tool: {tool_name}")
        
        if tool_name not in self.tools:
            return ToolResult(
                success=False,
                error=f"Tool '{tool_name}' not found. Available tools: {list(self.tools.keys())}"
            )
        
        try:
            arguments = json.loads(tool_call.function.arguments)
            
            if Config.DEBUG_MODE:
                print(f"� Arguments: {arguments}")
            
            tool = self.tools[tool_name]
            result = await tool.execute(**arguments)
            
            if Config.DEBUG_MODE:
                status = "✅" if result.success else "❌"
                print(f"{status} Tool execution result: {result.success}")
            
            return result
            
        except json.JSONDecodeError as e:
            return ToolResult(
                success=False,
                error=f"Invalid JSON in function arguments: {str(e)}"
            )
        except TypeError as e:
            return ToolResult(
                success=False,
                error=f"Invalid arguments for tool '{tool_name}': {str(e)}"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Tool execution failed: {str(e)}"
            )
    
    def get_conversation_stats(self) -> Dict[str, Any]:
        return {
            "total_messages": len(self.memory.messages),
            "available_tools": list(self.tools.keys()),
            "memory_summary": self.memory.get_conversation_summary(),
            "context": self.memory.get_context()
        }
    
    def clear_conversation(self):
        self.memory.clear()
        self.memory.add_message("system", get_system_prompt())
        
        if Config.DEBUG_MODE:
            print("�️ Conversation cleared")
