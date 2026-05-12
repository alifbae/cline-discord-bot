FROM python:3.12-slim

# Install Node.js and dependencies for Cline CLI
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    ca-certificates \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Docker CLI binary directly
RUN curl -fsSL https://download.docker.com/linux/static/stable/x86_64/docker-24.0.7.tgz | \
    tar xzvf - --strip 1 -C /usr/local/bin docker/docker && \
    chmod +x /usr/local/bin/docker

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
