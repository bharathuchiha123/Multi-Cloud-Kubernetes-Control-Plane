"""
Git service for managing GitOps operations.
Handles repository initialization, commits, and branch management.
"""

import os
import shutil
from datetime import datetime

try:
    from git import Repo, InvalidGitRepositoryError
    GIT_AVAILABLE = True
except ImportError:
    # Git not installed, set dummy classes
    GIT_AVAILABLE = False
    Repo = None
    InvalidGitRepositoryError = Exception

from config import Config

class GitService:
    """Service class for Git repository operations."""
    
    def __init__(self, repo_path=None):
        """
        Initialize Git service.
        
        Args:
            repo_path: Path to Git repository (optional, uses config if not provided)
        """
        self.repo_path = repo_path or Config.GIT_REPO_PATH
        self.repo = None
        
        if not GIT_AVAILABLE:
            print("⚠️  Git not installed - GitOps features will be disabled")
            print("   Install Git from: https://git-scm.com/download/win")
            return
        
        # Initialize repo only if Git is available
        self._initialize_repo_if_needed()
    
    def _initialize_repo_if_needed(self):
        """Initialize repository if Git is available."""
        try:
            os.makedirs(self.repo_path, exist_ok=True)
            try:
                self.repo = Repo(self.repo_path)
            except InvalidGitRepositoryError:
                self.repo = Repo.init(self.repo_path)
                readme_path = os.path.join(self.repo_path, 'README.md')
                if not os.path.exists(readme_path):
                    with open(readme_path, 'w') as f:
                        f.write("# Kubernetes Manifests Repository\n")
                        f.write(f"\nLast updated: {datetime.utcnow().isoformat()}\n")
                self.repo.index.add(['README.md'])
                self.repo.index.commit("Initial commit")
        except Exception as e:
            print(f"⚠️  Git repo initialization warning: {e}")
    
    def initialize_repo(self):
        """
        Initialize Git repository if it doesn't exist.
        
        Returns:
            tuple: (success: bool, message: str)
        """
        if not GIT_AVAILABLE:
            return False, "Git is not installed. Please install Git first."
        
        try:
            # Create directory if it doesn't exist
            os.makedirs(self.repo_path, exist_ok=True)
            
            # Check if repo already exists
            try:
                self.repo = Repo(self.repo_path)
                return True, "Repository already initialized"
            except InvalidGitRepositoryError:
                # Initialize new repository
                self.repo = Repo.init(self.repo_path)
                
                # Create initial commit
                readme_path = os.path.join(self.repo_path, 'README.md')
                if not os.path.exists(readme_path):
                    with open(readme_path, 'w') as f:
                        f.write("# Kubernetes Manifests Repository\n\n")
                        f.write("This repository contains Kubernetes manifests managed by the Multi-Cloud Control Plane.\n")
                        f.write(f"\nLast updated: {datetime.utcnow().isoformat()}\n")
                
                self.repo.index.add(['README.md'])
                self.repo.index.commit("Initial commit - Repository initialized")
                
                return True, "Repository initialized successfully"
                
        except Exception as e:
            return False, f"Failed to initialize repository: {str(e)}"
    
    def save_manifest(self, manifest_content, manifest_name, cluster_name):
        """
        Save a Kubernetes manifest to the Git repository and commit changes.
        
        Args:
            manifest_content: YAML content of the manifest
            manifest_name: Name of the manifest
            cluster_name: Name of the target cluster
            
        Returns:
            tuple: (success: bool, message: str, commit_id: str)
        """
        if not GIT_AVAILABLE:
            return False, "Git is not installed. GitOps features are disabled.", None
        
        try:
            # Ensure repo is initialized
            success, message = self.initialize_repo()
            if not success:
                return False, message, None
            
            # Create cluster-specific directory
            cluster_dir = os.path.join(self.repo_path, 'clusters', cluster_name)
            os.makedirs(cluster_dir, exist_ok=True)
            
            # Save manifest file
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            filename = f"{manifest_name}_{timestamp}.yaml"
            filepath = os.path.join(cluster_dir, filename)
            
            with open(filepath, 'w') as f:
                f.write(manifest_content)
            
            # Stage and commit
            relative_path = os.path.relpath(filepath, self.repo_path)
            self.repo.index.add([relative_path])
            
            commit_message = f"Deploy {manifest_name} to {cluster_name}\n\nTimestamp: {timestamp}"
            commit = self.repo.index.commit(
                commit_message,
                author=f"{Config.GIT_COMMIT_AUTHOR_NAME} <{Config.GIT_COMMIT_AUTHOR_EMAIL}>"
            )
            
            return True, f"Manifest saved and committed: {filename}", commit.hexsha
            
        except Exception as e:
            return False, f"Failed to save manifest: {str(e)}", None
    
    def get_commit_history(self, limit=10):
        """
        Get recent commit history.
        
        Args:
            limit: Number of commits to retrieve
            
        Returns:
            list: List of commit dictionaries
        """
        try:
            # Ensure repo is initialized
            success, message = self.initialize_repo()
            if not success:
                return []
            
            commits = []
            for commit in self.repo.iter_commits(max_count=limit):
                commits.append({
                    'hash': commit.hexsha[:8],
                    'full_hash': commit.hexsha,
                    'message': commit.message.strip(),
                    'author': str(commit.author),
                    'committed_at': datetime.fromtimestamp(commit.committed_date).isoformat()
                })
            
            return commits
            
        except Exception as e:
            print(f"Error getting commit history: {str(e)}")
            return []
    
    def get_current_branch(self):
        """
        Get the current branch name.
        
        Returns:
            str: Current branch name
        """
        try:
            if self.repo:
                return self.repo.active_branch.name
            return Config.GIT_BRANCH
        except Exception:
            return Config.GIT_BRANCH
    
    def get_latest_commit(self):
        """
        Get the latest commit information.
        
        Returns:
            dict: Latest commit information
        """
        try:
            # Ensure repo is initialized
            success, message = self.initialize_repo()
            if not success:
                return {}
            
            latest_commit = next(self.repo.iter_commits(max_count=1))
            
            return {
                'hash': latest_commit.hexsha[:8],
                'full_hash': latest_commit.hexsha,
                'message': latest_commit.message.strip(),
                'author': str(latest_commit.author),
                'committed_at': datetime.fromtimestamp(latest_commit.committed_date).isoformat()
            }
        except Exception:
            return {}
    
    def simulate_push(self):
        """
        Simulate pushing to a remote repository.
        In MVP, this just logs the action.
        In production, this would push to GitHub, GitLab, etc.
        
        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            # In production, you would do:
            # self.repo.remotes.origin.push()
            
            latest_commit = self.get_latest_commit()
            if latest_commit:
                return True, f"Simulated push to remote (commit: {latest_commit['hash']})"
            return True, "No commits to push"
            
        except Exception as e:
            return False, f"Push simulation failed: {str(e)}"
    
    def get_repo_status(self):
        """
        Get the current status of the repository.
        
        Returns:
            dict: Repository status information
        """
        try:
            # Ensure repo is initialized
            success, message = self.initialize_repo()
            if not success:
                return {'status': 'error', 'message': message}
            
            # Check for uncommitted changes
            is_dirty = self.repo.is_dirty()
            untracked_files = self.repo.untracked_files
            
            return {
                'status': 'clean' if not is_dirty and not untracked_files else 'modified',
                'branch': self.get_current_branch(),
                'is_dirty': is_dirty,
                'untracked_files': len(untracked_files),
                'latest_commit': self.get_latest_commit(),
                'total_commits': len(list(self.repo.iter_commits()))
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f"Failed to get repo status: {str(e)}"
            }
