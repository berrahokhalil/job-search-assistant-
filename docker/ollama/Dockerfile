FROM ollama/ollama:latest
RUN ollama serve & sleep 5 && \
    ollama pull llama3.1:8b && \
    ollama pull nomic-embed-text
