FROM python:3.11-slim

WORKDIR /workspace

# Create sandbox user
RUN useradd -m -u 1000 sandbox

# Switch to non-root user
USER sandbox

ENTRYPOINT ["python"]
