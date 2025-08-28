.PHONY: build run test clean docker-build docker-run k8s-deploy k8s-clean

# Local development
install:
    pip install -e .

run:
    python server.py

test:
    python test_client.py

clean:
    rm -rf __pycache__ *.egg-info build dist .pytest_cache

# Docker commands
docker-build:
    docker build -t basic-excel-mcp:latest .

docker-run:
    docker run -p 8080:8080 basic-excel-mcp:latest

docker-compose-up:
    docker-compose up -d

docker-compose-down:
    docker-compose down

# Kubernetes commands
k8s-deploy:
    kubectl apply -f k8s-deployment.yaml

k8s-clean:
    kubectl delete -f k8s-deployment.yaml

k8s-logs:
    kubectl logs -l app=basic-excel-mcp -f

k8s-status:
    kubectl get pods -l app=basic-excel-mcp
    kubectl get services basic-excel-mcp-service

# Development helpers
format:
    black .
    isort .

lint:
    flake8 .
    mypy .