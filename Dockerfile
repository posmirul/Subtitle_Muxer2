FROM python:3.11-slim

# Install FFmpeg and libmagic1 without cache bloat
RUN apt-get update && \
    apt-get install -y ffmpeg libmagic1 && \
    rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy project files
COPY . /app/

# Install Python packages
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install backoff

# Run both gunicorn and bot.py concurrently
CMD sh -c "gunicorn app:app & python bot.py"
