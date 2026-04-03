# powerplant-coding-challenge

## Docker Deployment

### Prerequisites
- Docker installed on your system
- Docker Compose (optional, for easier management)

### Build and Run with Docker

1. **Build the Docker image:**
   ```bash
   docker build -t powerplant-api .
   ```

2. **Run the container:**
   ```bash
   docker run -p 8888:8888 powerplant-api
   ```

### Using Docker Compose (Recommended)

1. **Start the application:**
   ```bash
   docker-compose up --build
   ```

2. **Run in background:**
   ```bash
   docker-compose up -d --build
   ```

3. **Stop the application:**
   ```bash
   docker-compose down
   ```

The API will be available at `http://localhost:8888`

## Unit test
You can run the unit tests with the following command: `python -m pytest`.
