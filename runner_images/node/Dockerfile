FROM node:20-alpine

WORKDIR /workspace

# Create sandbox user
RUN adduser -D -u 1000 sandbox

# Switch to non-root user
USER sandbox

ENTRYPOINT ["node"]
