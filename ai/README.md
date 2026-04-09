# Multi-Cloud Kubernetes Control Plane

A production-style web application that provides a unified dashboard to manage Kubernetes clusters across multiple cloud providers (GKE, EKS, AKS).

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-green.svg)

## 🚀 Features

- **Multi-Cloud Support**: Manage GKE, EKS, and AKS clusters from one dashboard
- **Cluster Management**: Add, monitor, and delete Kubernetes clusters
- **Health Monitoring**: Real-time cluster health checks and resource utilization
- **Deployment Management**: Deploy Kubernetes manifests with GitOps integration
- **Provider Abstraction**: Automatic mapping of storage and networking configs per provider
- **GitOps Integration**: ArgoCD support with automatic commits and sync
- **Rollback Support**: Easy rollback to previous deployments
- **Modern UI**: Dark mode dashboard with charts and real-time updates
- **REST API**: Complete API for programmatic access

## 📋 Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Git
- Docker and Docker Compose (optional, for containerized deployment)
- Kubernetes cluster (optional, for testing)

## 🛠️ Local Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ai
```

### 2. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Initialize the Database

The database is automatically initialized when you first run the application. SQLite is used for the MVP.

### 4. Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

### 5. Login

- **Username**: `admin`
- **Password**: `admin123`

## 🐳 Docker Setup

### Build and Run with Docker Compose

```bash
docker-compose up --build
```

This will:
- Build the Flask backend image
- Start the container on port 5000
- Mount volumes for persistence
- Set up health checks

### Access the Application

Open your browser and navigate to: `http://localhost:5000`

### Stop the Application

```bash
docker-compose down
```

## 📁 Project Structure

```
project-root/
│
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── requirements.txt       # Python dependencies
│   ├── config.py             # Configuration settings
│   ├── Dockerfile            # Docker configuration
│   ├── routes/               # API route handlers
│   │   ├── auth.py          # Authentication routes
│   │   ├── clusters.py      # Cluster management routes
│   │   ├── deployments.py   # Deployment routes
│   │   └── gitops.py        # GitOps routes
│   ├── services/             # Business logic services
│   │   ├── kubernetes_service.py    # K8s cluster operations
│   │   ├── provider_mapper.py       # Provider abstraction
│   │   ├── git_service.py           # Git operations
│   │   └── argocd_service.py        # ArgoCD integration
│   ├── database/             # Database models
│   │   ├── models.py        # SQLAlchemy models
│   │   └── db.py            # Database initialization
│   └── utils/               # Utility functions
│       ├── manifest_parser.py   # YAML parsing
│       ├── validators.py        # Input validation
│       └── logger.py            # Logging setup
│
├── frontend/
│   ├── index.html           # Login page
│   ├── dashboard.html       # Main dashboard
│   ├── clusters.html        # Cluster management
│   ├── deployments.html     # Deployment management
│   ├── settings.html        # Settings page
│   ├── css/
│   │   ├── style.css        # Main styles
│   │   ├── dashboard.css    # Dashboard styles
│   │   └── responsive.css   # Responsive design
│   └── js/
│       ├── api.js           # API client
│       ├── app.js           # Main app logic
│       ├── dashboard.js     # Dashboard functionality
│       ├── clusters.js      # Cluster management
│       └── deployments.js   # Deployment management
│
├── kubernetes/
│   ├── manifests/           # K8s deployment manifests
│   ├── argocd/             # ArgoCD configurations
│   └── flux/               # Flux configurations
│
├── docker-compose.yml       # Docker Compose configuration
└── README.md               # This file
```

## 🔌 API Endpoints

### Authentication

- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `GET /api/auth/session` - Get current session

### Clusters

- `GET /api/clusters` - List all clusters
- `POST /api/clusters` - Add new cluster (multipart form)
- `GET /api/clusters/<id>` - Get cluster details
- `DELETE /api/clusters/<id>` - Delete cluster
- `GET /api/clusters/<id>/health` - Check cluster health

### Deployments

- `GET /api/deployments` - List all deployments
- `POST /api/deployments` - Deploy manifest
- `GET /api/deployments/<id>` - Get deployment details
- `POST /api/deployments/<id>/rollback` - Rollback deployment
- `POST /api/deployments/validate` - Validate manifest

### GitOps

- `GET /api/gitops/status` - Get GitOps status
- `POST /api/gitops/sync` - Trigger ArgoCD sync
- `GET /api/gitops/history` - Get Git commit history
- `GET /api/gitops/drift` - Check configuration drift
- `GET /api/gitops/applications` - List ArgoCD applications

## ☸️ Kubernetes Testing

### Deploy to Kubernetes Cluster

```bash
kubectl apply -f kubernetes/manifests/configmap.yaml
kubectl apply -f kubernetes/manifests/secret.yaml
kubectl apply -f kubernetes/manifests/deployment.yaml
kubectl apply -f kubernetes/manifests/service.yaml
```

### Check Deployment Status

```bash
kubectl get pods -l app=k8s-control-plane
kubectl get svc k8s-control-plane-service
```

### Access the Application

```bash
# Get the external IP
kubectl get svc k8s-control-plane-service

# Or use port-forward
kubectl port-forward svc/k8s-control-plane-service 5000:80
```

## 🔄 ArgoCD Integration

### Setup ArgoCD

1. Install ArgoCD in your cluster:
```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
```

2. Get the initial admin password:
```bash
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d
```

3. Configure the application:
```bash
kubectl apply -f kubernetes/argocd/application.yaml
```

### How GitOps Works in This Platform

1. User uploads a Kubernetes manifest through the UI
2. Backend validates the manifest
3. Provider-specific transformations are applied
4. Manifest is saved to the Git repository
5. Changes are committed automatically
6. ArgoCD detects the changes and syncs
7. Deployment status is updated in the dashboard

## 🗄️ Database

The application uses SQLite for the MVP. The database file is created automatically at:
```
backend/k8s_control_plane.db
```

### Database Models

- **User**: Authentication and authorization
- **Cluster**: Cluster information and status
- **Deployment**: Deployment history and metadata

### Reset Database

To reset the database, simply delete the SQLite file and restart the application:

```bash
rm backend/k8s_control_plane.db
python backend/app.py
```

## 🔐 Security

- Passwords are hashed using bcrypt
- Session-based authentication
- Input validation on all endpoints
- File upload validation
- SQL injection protection (SQLAlchemy ORM)

### Production Recommendations

- Change the default `SECRET_KEY`
- Use PostgreSQL or MySQL instead of SQLite
- Enable HTTPS
- Implement rate limiting
- Add CSRF protection
- Use environment variables for sensitive data

## 🎨 UI Features

- Dark mode premium design
- Responsive layout (mobile, tablet, desktop)
- Interactive charts (Chart.js)
- Toast notifications
- Modal dialogs
- Loading spinners
- Status badges
- Smooth animations and transitions

## 🧪 Testing

### Test with Sample Manifest

1. Login to the dashboard
2. Navigate to "Clusters" and add a cluster (or skip for testing)
3. Navigate to "Deployments"
4. Click "Deploy Manifest"
5. Use the sample manifest from `kubernetes/manifests/examples/sample-deployment.yaml`
6. Click "Deploy"

### API Testing with cURL

```bash
# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Get clusters
curl http://localhost:5000/api/clusters

# Get deployments
curl http://localhost:5000/api/deployments
```

## 🔧 Configuration

Environment variables in `config.py`:

- `SECRET_KEY`: Flask secret key
- `DATABASE_URL`: Database connection string
- `ARGOCD_SERVER_URL`: ArgoCD server URL
- `LOG_LEVEL`: Logging level (INFO, DEBUG, ERROR)
- `FLASK_ENV`: Flask environment (development, production)

## 📊 Provider Abstraction

The platform automatically maps generic configurations to provider-specific values:

### Storage Classes

| Generic | GKE | EKS | AKS |
|---------|-----|-----|-----|
| standard | standard-rwo | gp2 | managed-premium |
| ssd | premium-rwo | io1 | ultra |

### Load Balancers

| Generic | GKE | EKS | AKS |
|---------|-----|-----|-----|
| LoadBalancer | gce | alb | azure-lb |

## 🐛 Troubleshooting

### Common Issues

**Issue**: Database not created
```bash
# Solution: Check permissions and restart
chmod 755 backend/
python backend/app.py
```

**Issue**: Port 5000 already in use
```bash
# Solution: Change port in app.py
app.run(host='0.0.0.0', port=5001, debug=True)
```

**Issue**: Module not found
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

**Issue**: Git repository errors
```bash
# Solution: Ensure git is installed
git --version
# Initialize manually if needed
cd backend/git_repo
git init
```

## 📝 License

This project is open-source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues and questions, please open an issue on GitHub.

## 🎯 Roadmap

- [ ] Add support for more cloud providers
- [ ] Implement real ArgoCD API integration
- [ ] Add multi-user support with role-based access control
- [ ] Implement webhook notifications
- [ ] Add cluster auto-scaling controls
- [ ] Support Helm charts
- [ ] Add monitoring and alerting
- [ ] Implement backup and restore functionality

---

**Built with ❤️ for the Kubernetes community**
