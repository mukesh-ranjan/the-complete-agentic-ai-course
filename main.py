import asyncio
import sys
from typing import Optional
from colorama import init, Fore, Style
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

# Import our core modules
from core.agent import PersonalAssistantAgent
from tools.calculator import CalculatorTool
from tools.web_search import WebSearchTool
from utils.config import Config
from utils.logger import setup_logger

init(autoreset=True)
console = Console()

class PersonalAssistantCLI:
    
    def __init__(self):
        self.agent = PersonalAssistantAgent()
        self.logger = setup_logger("CLI")
        self._register_tools()
        self.running = True
        
    def _register_tools(self):
        self.agent.register_tool(CalculatorTool())
        self.agent.register_tool(WebSearchTool())
        
    def _display_welcome(self):
        welcome_text = Text()
        welcome_text.append("� Personal Assistant Agent", style="bold blue")
        welcome_text.append("\n\nAvailable Commands:\n", style="bold")
        welcome_text.append("  • Type any message to chat with the assistant\n")
        welcome_text.append("  • /help - Show this help message\n")
        welcome_text.append("  • /tools - List available tools\n") 
        welcome_text.append("  • /stats - Show conversation statistics\n")
        welcome_text.append("  • /clear - Clear conversation history\n")
        welcome_text.append("  • /debug - Toggle debug mode\n")
        welcome_text.append("  • /quit or /exit - Exit the application\n\n")
        welcome_text.append("Available Tools:\n", style="bold")
        for tool_name in self.agent.get_available_tools():
            welcome_text.append(f"  • {tool_name}\n")
        welcome_text.append("\nType your message or command:", style="bold green")
        
        console.print(Panel(welcome_text, title="Welcome", border_style="blue"))
        
    def _display_help(self):
        help_text = Text()
        help_text.append("Personal Assistant Agent Help\n", style="bold blue")
        help_text.append("\nThis is an AI-powered assistant that can:\n")
        help_text.append("• Perform mathematical calculations\n")
        help_text.append("• Search the web for information\n")
        help_text.append("• Maintain conversation context\n")
        help_text.append("• Execute multiple tool operations\n\n")
        help_text.append("Commands:\n", style="bold")
        help_text.append("  /help    - Show this help\n")
        help_text.append("  /tools   - List available tools\n")
        help_text.append("  /stats   - Show statistics\n")
        help_text.append("  /clear   - Clear conversation\n")
        help_text.append("  /debug   - Toggle debug mode\n")
        help_text.append("  /quit    - Exit application\n")
        
        console.print(Panel(help_text, title="Help", border_style="green"))
        
    def _display_tools(self):
        tools_text = Text()
        tools_text.append("Available Tools\n", style="bold blue")
        
        for tool_name, tool in self.agent.tools.items():
            tools_text.append(f"\n{tool_name}:\n", style="bold yellow")
            tools_text.append(f"  {tool.description}\n")
            
        console.print(Panel(tools_text, title="Tools", border_style="yellow"))
        
    def _display_stats(self):
        stats = self.agent.get_conversation_stats()
        
        stats_text = Text()
        stats_text.append("Conversation Statistics\n", style="bold blue")
        stats_text.append(f"\nTotal Messages: {stats['total_messages']}\n")
        stats_text.append(f"Available Tools: {len(stats['available_tools'])}\n")
        stats_text.append(f"Tool Names: {', '.join(stats['available_tools'])}\n")
        stats_text.append(f"Memory Context: {stats['context']}\n")
        
        if stats['memory_summary']:
            stats_text.append(f"Memory Summary: {stats['memory_summary']}\n")
            
        console.print(Panel(stats_text, title="Statistics", border_style="cyan"))
        
    def _handle_command(self, user_input: str) -> bool:
        command = user_input.lower().strip()
        
        if command in ['/quit', '/exit']:
            console.print("👋 Goodbye!", style="bold green")
            self.running = False
            return True
            
        elif command == '/help':
            self._display_help()
            return True
            
        elif command == '/tools':
            self._display_tools()
            return True
            
        elif command == '/stats':
            self._display_stats()
            return True
            
        elif command == '/clear':
            self.agent.clear_conversation()
            console.print("🗑️ Conversation cleared!", style="bold yellow")
            return True
            
        elif command == '/debug':
            Config.DEBUG_MODE = not Config.DEBUG_MODE
            status = "enabled" if Config.DEBUG_MODE else "disabled"
            console.print(f"🐛 Debug mode {status}!", style="bold yellow")
            return True
            
        return False
        
    async def _process_message(self, user_input: str):
        try:
            with console.status("[bold green]Assistant thinking...", spinner="dots"):
                response = await self.agent.process_message(user_input)
            
            response_text = Text(response)
            console.print(Panel(response_text, title="Assistant", border_style="green"))
            
        except KeyboardInterrupt:
            console.print("\n⏹️ Operation cancelled by user", style="bold yellow")
        except Exception as e:
            console.print(f"❌ Error: {str(e)}", style="bold red")
            if Config.DEBUG_MODE:
                import traceback
                console.print(traceback.format_exc(), style="dim red")
                
    async def run(self):
        try:
            self._display_welcome()
            
            while self.running:
                try:
                    user_input = console.input("\n[bold green]You:[/bold green] ").strip()
                    
                    if not user_input:
                        continue
                    
                    if not self._handle_command(user_input):
                        await self._process_message(user_input)
                        
                except KeyboardInterrupt:
                    console.print("\n\n👋 Goodbye!", style="bold green")
                    break
                except EOFError:
                    console.print("\n\n👋 Goodbye!", style="bold green") 
                    break
                    
        except Exception as e:
            console.print(f"❌ Fatal error: {str(e)}", style="bold red")
            if Config.DEBUG_MODE:
                import traceback
                console.print(traceback.format_exc(), style="dim red")
            sys.exit(1)

async def main():
    try:
        Config.validate()
        cli = PersonalAssistantCLI()
        await cli.run()
        
    except ValueError as e:
        console.print(f"❌ Configuration Error: {str(e)}", style="bold red")
        console.print("\n📝 Please create a .env file with required configuration:", style="bold yellow")
        console.print("OPENAI_API_KEY=your_openai_api_key_here")
        console.print("SERPER_API_KEY=your_serper_api_key_here  # Optional for web search")
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n\n👋 Goodbye!", style="bold green")
        sys.exit(0)
    except Exception as e:
        console.print(f"❌ Fatal error: {str(e)}", style="bold red")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
