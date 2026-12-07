FROM gcc:13-bookworm

WORKDIR /workspace

# Create sandbox user
RUN useradd -m -u 1000 sandbox

# Switch to non-root user
USER sandbox

ENTRYPOINT ["bash"]
