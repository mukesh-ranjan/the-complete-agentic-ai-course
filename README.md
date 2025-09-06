# Personal Assistant Agent

A sophisticated AI-powered personal assistant built with OpenAI's GPT models, featuring tool-calling capabilities, conversation memory, and an interactive CLI interface.

## 🚀 Features

- **Interactive CLI Interface**: Rich, user-friendly command-line interface with colored output
- **Tool Integration**: Extensible tool system with calculator and web search capabilities
- **Conversation Memory**: Maintains context across conversations with smart memory management
- **ReAct Pattern**: Implements Reasoning and Acting pattern for complex task handling
- **Async Architecture**: Built with async/await for responsive performance
- **Error Handling**: Comprehensive error handling with detailed logging
- **Debug Mode**: Built-in debugging capabilities for development and troubleshooting

## 🛠️ Available Tools

- **Calculator**: Safely performs mathematical calculations using AST parsing
- **Web Search**: Searches the web for current information using Serper API
- **Memory Management**: Tracks conversation history and context
- **Future Tools**: Email sending, calendar management (placeholder implementations)

## 📋 Requirements

- Python 3.8+
- OpenAI API key
- Serper API key (optional, for web search)

## 🔧 Installation

1. **Clone/Download the project**
   ```bash
   cd personal_assistant_agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   
   Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   SERPER_API_KEY=your_serper_api_key_here
   ```

## 🚀 Usage

### Basic Usage

Run the assistant:
```bash
python main.py
```

### Available Commands

Once running, you can use these commands:

- **Chat**: Type any message to interact with the assistant
- `/help` - Show help information
- `/tools` - List available tools
- `/stats` - Show conversation statistics
- `/clear` - Clear conversation history
- `/debug` - Toggle debug mode
- `/quit` or `/exit` - Exit the application

### Example Interactions

**Calculator:**
```
You: What's 25 * 4 + 10?
Assistant: Let me calculate that for you.
The result is: 25 * 4 + 10 = 110
```

**Web Search:**
```
You: What's the latest news about AI?
Assistant: Let me search for the latest AI news...
[Returns current search results with summaries]
```

**Complex Queries:**
```
You: Calculate the compound interest on $1000 at 5% for 3 years, then search for current savings account rates
Assistant: [Performs calculation, then searches web for current rates]
```

## 🏗️ Project Structure

```
personal_assistant_agent/
├── core/
│   ├── agent.py          # Main agent implementation
│   ├── memory.py         # Conversation memory management
│   └── prompts.py        # System prompts and templates
├── tools/
│   ├── base_tool.py      # Base tool interface
│   ├── calculator.py     # Mathematical calculator tool
│   ├── web_search.py     # Web search tool
│   ├── calendar_manager.py # Future: Calendar integration
│   └── email_sender.py   # Future: Email capabilities
├── utils/
│   ├── config.py         # Configuration management
│   └── logger.py         # Logging utilities
├── tests/
│   ├── test_agent.py     # Agent tests
│   └── test_tools.py     # Tool tests
├── main.py               # CLI application entry point
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
└── README.md           # This file
```

## 🧪 Testing

Run the core functionality test:
```bash
python test_core.py
```

Run unit tests:
```bash
python -m pytest tests/
```

## ⚙️ Configuration

Configure the assistant through environment variables in `.env`:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini

# Optional
SERPER_API_KEY=your_serper_api_key_here
AGENT_NAME=Personal Assistant
MAX_MEMORY_SIZE=50
DEBUG_MODE=false
```

## 🔧 Development

### Adding New Tools

1. Create a new tool class in `tools/`:
   ```python
   from .base_tool import BaseTool, ToolResult
   
   class MyTool(BaseTool):
       def __init__(self):
           super().__init__("my_tool", "Description of my tool")
       
       def get_schema(self):
           return {
               "type": "object",
               "properties": {"param": {"type": "string"}},
               "required": ["param"]
           }
       
       async def execute(self, param: str) -> ToolResult:
           # Implementation here
           return ToolResult(success=True, data={"result": "success"})
   ```

2. Register the tool in `main.py`:
   ```python
   self.agent.register_tool(MyTool())
   ```

### Debugging

Enable debug mode for detailed logging:
```bash
# In CLI
/debug

# Or set environment variable
DEBUG_MODE=true
```

## 📝 Logging

Logs are automatically saved to `logs/assistant_YYYYMMDD.log` with detailed information about:
- Tool executions
- API calls
- Error traces
- Memory operations

## 🔒 Security

- API keys are loaded from environment variables
- Mathematical expressions are safely parsed using AST
- Input validation and sanitization
- Error handling prevents information leakage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is part of "The Complete Agentic AI Course" educational material.

## 🐛 Troubleshooting

**Common Issues:**

1. **Import errors**: Make sure all dependencies are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **API key errors**: Check your `.env` file has valid API keys
   ```bash
   cat .env  # Verify keys are present
   ```

3. **Permission errors**: Ensure Python has write access for logs directory

4. **Network issues**: Check internet connection for web search functionality

**Getting Help:**

- Check the logs in `logs/` directory for detailed error information
- Enable debug mode with `/debug` command
- Run `python test_core.py` to verify core functionality

## 🎯 Future Enhancements

- Email integration (Gmail API)
- Calendar management (Google Calendar)
- File operations
- Task scheduling
- Voice interaction
- Web interface
- Plugin system
- Multi-language support