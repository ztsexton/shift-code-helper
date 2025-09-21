# Kubernetes Deployment Guide

This directory contains Kubernetes manifests for deploying the SHIFT Code Tracker application.

## Files Overview

- `persistent-volume.yaml` - PersistentVolume and PersistentVolumeClaim for data storage
- `configmap.yaml` - ConfigMap for application configuration and Secrets
- `deployment.yaml` - Main application deployment
- `service.yaml` - Service and Ingress for external access
- `rbac.yaml` - ServiceAccount and RBAC permissions
- `scaling.yaml` - PodDisruptionBudget and HorizontalPodAutoscaler

## Prerequisites

1. Kubernetes cluster (1.19+)
2. Ingress controller (nginx recommended)
3. Metrics server (for HPA)
4. Docker image built and available

## Deployment Steps

### 1. Build and Push Docker Image

```bash
# Build the image
docker build -t shift-code-tracker:latest .

# Tag for your registry
docker tag shift-code-tracker:latest your-registry/shift-code-tracker:latest

# Push to registry
docker push your-registry/shift-code-tracker:latest
```

### 2. Update Image Reference

Edit `deployment.yaml` and update the image reference:

```yaml
containers:
- name: shift-code-tracker
  image: your-registry/shift-code-tracker:latest
```

### 3. Deploy to Kubernetes

```bash
# Deploy all manifests
kubectl apply -f k8s/

# Or deploy in order
kubectl apply -f k8s/rbac.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/persistent-volume.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/scaling.yaml
```

### 4. Verify Deployment

```bash
# Check pod status
kubectl get pods -l app=shift-code-tracker

# Check service
kubectl get svc shift-code-tracker-service

# Check ingress
kubectl get ingress shift-code-tracker-ingress

# Check PVC
kubectl get pvc shift-code-data-pvc
```

### 5. Access the Application

If using the ingress:
- Add `shift-codes.local` to your `/etc/hosts` file pointing to your cluster IP
- Access via: `http://shift-codes.local`

Or use port-forwarding for local testing:
```bash
kubectl port-forward svc/shift-code-tracker-service 8080:80
```
Then access via: `http://localhost:8080`

## Configuration

### Environment Variables

The application can be configured via the ConfigMap in `configmap.yaml`:

- `DATA_FILE_PATH` - Path to the JSON storage file
- `LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)
- `DEBUG` - Enable debug mode
- `MOCK_EXTERNAL_SERVICE` - Use mock external service
- `CLEANUP_EXPIRED_DAYS` - Days to keep expired codes

### Secrets

Update the secrets in `configmap.yaml`:

- `external-api-key` - API key for external service
- `external-api-url` - URL for external SHIFT code API

## Scaling

The application includes:

- **HPA**: Automatically scales pods based on CPU/memory usage
- **PDB**: Ensures at least 1 pod is always available during updates
- **Multiple replicas**: Runs 2 replicas by default for high availability

## Storage

- **PersistentVolume**: 1Gi storage for JSON data persistence
- **Backup**: Data persists across pod restarts and deployments
- **Access Mode**: ReadWriteOnce (single pod access)

## Monitoring and Health Checks

The deployment includes:

- **Liveness Probe**: Checks if the application is running
- **Readiness Probe**: Checks if the application is ready to serve traffic
- **Startup Probe**: Gives the application time to start up

## Security

- **Non-root user**: Runs as user ID 1000
- **RBAC**: Minimal required permissions
- **Security context**: Restricted security settings
- **Resource limits**: CPU and memory limits set

## Troubleshooting

### Check pod logs
```bash
kubectl logs -l app=shift-code-tracker
```

### Check events
```bash
kubectl get events --sort-by=.metadata.creationTimestamp
```

### Check persistent volume
```bash
kubectl describe pv shift-code-data-pv
kubectl describe pvc shift-code-data-pvc
```

### Access pod directly
```bash
kubectl exec -it deployment/shift-code-tracker -- /bin/bash
```
