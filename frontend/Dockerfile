# Development Dockerfile for Next.js with Bun
FROM oven/bun:1

WORKDIR /app

# Copy package files
COPY package.json bun.lockb* ./

# Install dependencies
RUN bun install

# Copy source code
COPY . .

# Expose port
EXPOSE 3000

# Default command for development
CMD ["bun", "run", "dev"]
