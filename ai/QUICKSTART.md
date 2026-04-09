# Quick Start Guide

## Get Started in 5 Minutes

### Option 1: Local Installation (Recommended for Development)

```bash
# 1. Navigate to backend directory
cd backend

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python app.py

# 4. Open browser
# http://localhost:5000
# Login: admin / admin123
```

### Option 2: Docker Installation (Recommended for Production)

```bash
# 1. Build and run with Docker Compose
docker-compose up --build

# 2. Open browser
# http://localhost:5000
# Login: admin / admin123
```

## First Steps After Login

### 1. Add a Kubernetes Cluster

1. Click "Clusters" in the sidebar
2. Click "Add Cluster" button
3. Enter cluster name (e.g., "my-gke-cluster")
4. Select cloud provider (GKE, EKS, or AKS)
5. Upload your kubeconfig file
6. Click "Add Cluster"

### 2. Check Cluster Health

1. In the Clusters page, click "Health Check"
2. View cluster status, node count, and resource usage

### 3. Deploy a Kubernetes Manifest

1. Click "Deployments" in the sidebar
2. Click "Deploy Manifest" button
3. Select target cluster
4. Enter deployment name (e.g., "web-app-v1")
5. Paste your Kubernetes YAML manifest
6. Click "Deploy"

### Sample Manifest to Test

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx
  labels:
    app: nginx
spec:
  replicas: 2
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
      - name: nginx
        image: nginx:1.21
        ports:
        - containerPort: 80
---
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  type: LoadBalancer
  selector:
    app: nginx
  ports:
  - protocol: TCP
    port: 80
    targetPort: 80
```

### 4. View Dashboard

1. Click "Dashboard" in the sidebar
2. View:
   - Total clusters and their health status
   - Total deployments
   - Provider distribution chart
   - CPU and memory utilization
   - Recent deployment activity

### 5. Rollback a Deployment

1. Go to "Deployments" page
2. Find the deployment you want to rollback
3. Click "Rollback" button
4. Confirm the rollback

## Common Tasks

### View GitOps Status

```bash
# API call
curl http://localhost:5000/api/gitops/status
```

### Trigger ArgoCD Sync

```bash
# API call
curl -X POST http://localhost:5000/api/gitops/sync \
  -H "Content-Type: application/json" \
  -d '{"app_name":"my-app"}'
```

### List All Clusters

```bash
curl http://localhost:5000/api/clusters
```

### List All Deployments

```bash
curl http://localhost:5000/api/deployments
```

## Troubleshooting

### Can't Login?
- Default credentials: `admin` / `admin123`
- Check if the database file exists: `backend/k8s_control_plane.db`
- If issues persist, delete the database file and restart the app

### Port 5000 Already in Use?
- Edit `backend/app.py` and change the port:
```python
app.run(host='0.0.0.0', port=5001, debug=True)
```

### Module Not Found Error?
```bash
cd backend
pip install -r requirements.txt
```

## Next Steps

- Read the full README.md for detailed documentation
- Explore the API endpoints
- Configure ArgoCD integration
- Deploy to a Kubernetes cluster
- Customize the UI theme in CSS files

## Need Help?

- Check the README.md for comprehensive documentation
- Review the code comments
- Check the logs in `backend/logs/app.log`

---

**Happy Kubernetes Managing! 🚀**
