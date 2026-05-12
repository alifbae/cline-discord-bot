FROM python:3.12-slim

# Install Node.js and npm for Cline CLI
RUN apt-get update && apt-get install -y \
    curl \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Cline CLI globally
RUN npm install -g @cline/cli

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy bot code
COPY bot.py .

# Make bot executable
RUN chmod +x bot.py

# Create workspace directory
RUN mkdir -p /workspace

# Run the bot
CMD ["python", "bot.py"]
