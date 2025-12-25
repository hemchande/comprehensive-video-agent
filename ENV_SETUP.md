# Environment Setup

## Required: Stream API Credentials

The CV ML Agent requires Stream API credentials to run. You have two options:

### Option 1: Copy from videoAgent (Recommended)

If you already have a working `.env` file in `videoAgent/`:

```bash
cd cvMLAgent
cp ../videoAgent/.env .env
```

### Option 2: Create New .env File

1. Create a `.env` file in the `cvMLAgent/` directory:

```bash
cd cvMLAgent
touch .env
```

2. Add your Stream API credentials:

```bash
# Required for video streaming
STREAM_API_KEY=your_stream_api_key_here
STREAM_API_SECRET=your_stream_api_secret_here

# LLM Provider (choose one)
GEMINI_API_KEY=your_gemini_api_key_here
# OR
OPENAI_API_KEY=your_openai_api_key_here
```

3. Get Stream API keys from: https://getstream.io/

## Verify Setup

After creating `.env`, test:

```bash
.venv/bin/python main.py
```

You should see the agent initialize without credential errors.

## Environment Variables

### Required:
- `STREAM_API_KEY` - Stream video API key
- `STREAM_API_SECRET` - Stream video API secret

### Optional:
- `GEMINI_API_KEY` - For Gemini LLM (recommended)
- `OPENAI_API_KEY` - For OpenAI LLM (alternative)
- `MONGODB_URI` - MongoDB connection (for session persistence)
- `MONGODB_DATABASE` - MongoDB database name

## Security Note

Never commit `.env` files to git! They contain sensitive API keys.
The `.gitignore` file already excludes `.env` files.







