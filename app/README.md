# Streamlit Web Interface

This directory contains the Streamlit web application for the Mining Equipment Maintenance Multi-Agent System.

## 🚀 Quick Start

### Run Locally

```bash
# From the project root directory
streamlit run app/streamlit_app.py
```

The app will open in your browser at `http://localhost:8501`

### Using the Interface

1. **Initialize System**: Click the "Initialize System" button in the sidebar
2. **Load Data**: Click "Load Data from S3" to fetch the latest maintenance data
3. **Start Chatting**: Type your questions in the chat input at the bottom
4. **View Results**: See responses, charts, and generated reports in real-time

## 📁 Files

- `streamlit_app.py` - Main application file with chat interface
- `.streamlit/config.toml` - Streamlit configuration (theme, server settings)
- `__init__.py` - Package initialization

## 🎨 Features

### Chat Interface
- **Conversational Memory**: Maintains context across the conversation
- **Real-time Responses**: Get instant answers to maintenance queries
- **Visual Feedback**: Clean, professional UI with timestamps
- **Message History**: Scroll through previous interactions

### Sidebar Controls
- **System Initialization**: One-click setup
- **Data Management**: Load and reload data from S3
- **Session Management**: Clear conversation history
- **Statistics**: View message counts and session stats
- **Generated Files**: Quick access to reports and charts
- **Quick Tips**: Example questions to get started

### File Management
- **Auto-display**: Generated charts appear in the sidebar
- **Recent Files**: Shows the 10 most recent outputs
- **File Preview**: View images inline
- **File Metadata**: See file sizes and types

## 💬 Example Interactions

```
User: How many alerts do we have?
Assistant: We have 1,247 total alerts across the fleet...

User: Which truck has the most?
Assistant: Unit 203 has the highest alert count with 87 alerts...

User: Show me a chart
Assistant: I've created a visualization... [displays chart]
```

## 🎨 Customization

### Theme Colors
Edit `.streamlit/config.toml` to change colors:
```toml
[theme]
primaryColor = "#1f4788"  # Main accent color
backgroundColor = "#ffffff"  # Page background
secondaryBackgroundColor = "#f0f2f6"  # Sidebar background
textColor = "#262730"  # Text color
```

### Layout
Modify `streamlit_app.py` to adjust:
- Page layout (wide/centered)
- Sidebar content
- Chat message styling
- Custom CSS

## 🚀 Deployment Options

### Streamlit Cloud (Recommended)
1. Push code to GitHub
2. Visit [share.streamlit.io](https://share.streamlit.io)
3. Connect your repository
4. Set environment variables (OpenAI API key, S3 credentials)
5. Deploy!

### Docker
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.address=0.0.0.0"]
```

### Azure Container Instances
```bash
az container create \
  --resource-group mining-maintenance \
  --name maintenance-chatbot \
  --image your-registry/maintenance-app:latest \
  --ports 8501 \
  --dns-name-label maintenance-bot \
  --environment-variables OPENAI_API_KEY=xxx BUCKET_NAME=xxx
```

## 🔒 Environment Variables

Required environment variables (set in Streamlit Cloud or .env):
- `OPENAI_API_KEY` - Your OpenAI API key
- `BUCKET_NAME` - S3 bucket name
- `ACCESS_KEY` - AWS access key
- `SECRET_KEY` - AWS secret key

## 🐛 Troubleshooting

### App Won't Start
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check that `.env` file exists with required credentials
- Verify you're running from the project root directory

### Data Won't Load
- Check S3 credentials in `.env`
- Verify bucket name and file paths
- Check network connectivity to S3

### Slow Responses
- OpenAI API may be rate-limited
- Large datasets may take time to process
- Consider caching data in session state

## 📊 Performance Tips

1. **Cache Data**: Use `@st.cache_data` for expensive operations
2. **Session State**: Store chatbot instance to avoid reinitialization
3. **Lazy Loading**: Load data only when needed
4. **Image Optimization**: Compress generated charts before displaying

## 🔐 Security Notes

- Never commit `.env` files with credentials
- Use Streamlit secrets for production deployments
- Implement user authentication for public deployments
- Validate and sanitize user inputs
- Use HTTPS in production

---

*For more information, see the main README in the project root.*
