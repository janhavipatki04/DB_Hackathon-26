import os
import uuid
import logging
import requests
from git import Repo, GitCommandError
from typing import Dict, Tuple

logger = logging.getLogger(__name__)

class GitHubAgent:
    """
    Agent for interacting with GitHub: managing branches, committing files,
    pushing to remote, and creating pull requests.
    """
    def __init__(self, repo_path: str = "."):
        self.repo_path = os.path.abspath(repo_path)
        self.repo = Repo(self.repo_path)
        
        self.github_token = os.environ.get("GITHUB_TOKEN")
        
        # Extract owner/repo from remote origin URL
        self.repo_full_name = self._get_repo_full_name()

    def _get_repo_full_name(self) -> str:
        """Extract 'owner/repo' from git remote origin URL."""
        try:
            origin_url = next(self.repo.remote("origin").urls)
            # Handle https://github.com/owner/repo.git or git@github.com:owner/repo.git
            if "github.com" in origin_url:
                parts = origin_url.split("github.com")[-1]
                parts = parts.lstrip(":/").replace(".git", "")
                return parts
        except StopIteration:
            pass
        except Exception:
            pass
        # Fallback for local testing
        return "janhavipatki04/DB_Hackathon-26"

    def create_branch(self) -> str:
        """Create a new feature branch and check it out."""
        # Ensure we are on a clean working tree from main/master if possible
        branch_name = f"feature/terraform-update-{uuid.uuid4().hex[:8]}"
        new_branch = self.repo.create_head(branch_name)
        new_branch.checkout()
        logger.info(f"Created and checked out branch: {branch_name}")
        return branch_name
        
    def write_terraform_files(self, files_by_display_name: Dict[str, str]) -> None:
        """
        Write files to the filesystem structured by plugin.
        files_by_display_name keys are expected to be "{plugin}/{filename}"
        """
        plugins_written = set()
        for display_name, code in files_by_display_name.items():
            plugin = display_name.split("/")[0]
            filename = display_name.split("/")[1]
            
            # plugin should already be e.g., 'cloudsql_plugin'
            service_dir = os.path.join(self.repo_path, "terraform", plugin)
            os.makedirs(service_dir, exist_ok=True)
            
            file_path = os.path.join(service_dir, filename)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(code)
            plugins_written.add(plugin)

        # Generate root provider.tf and main.tf in terraform/ root for unified execution
        terraform_root = os.path.join(self.repo_path, "terraform")
        provider_path = os.path.join(terraform_root, "provider.tf")
        root_main_path = os.path.join(terraform_root, "main.tf")

        provider_content = """terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.gcp_project_id
  region  = var.gcp_region
}

variable "gcp_project_id" {
  type        = string
  description = "GCP Project ID"
  default     = ""
}

variable "gcp_region" {
  type        = string
  description = "GCP Region"
  default     = "us-central1"
}
"""
        with open(provider_path, "w", encoding="utf-8") as f:
            f.write(provider_content)

        modules_hcl = []
        for plugin in sorted(plugins_written):
            modules_hcl.append(f'module "{plugin}" {{\n  source = "./{plugin}"\n}}\n')

        with open(root_main_path, "w", encoding="utf-8") as f:
            f.write("\n".join(modules_hcl))

    def commit_files(self, message: str = "Add generated Terraform configuration") -> str:
        """Stage terraform folder and commit."""
        terraform_dir = os.path.join(self.repo_path, "terraform")
        self.repo.index.add([terraform_dir])
        
        commit = self.repo.index.commit(message)
        logger.info(f"Committed changes: {commit.hexsha}")
        return commit.hexsha
        
    def push_branch(self, branch_name: str) -> None:
        """Push the branch to the remote repository."""
        try:
            origin = self.repo.remote(name="origin")
            # We need to push the new branch to origin
            origin.push(refspec=f"{branch_name}:{branch_name}", set_upstream=True)
            logger.info(f"Pushed branch {branch_name} to origin.")
        except Exception as e:
            logger.error(f"Failed to push branch: {e}")
            # We might be in a detached head or remote might be broken locally, but we don't crash
            pass

    def create_pull_request(self, branch_name: str, title: str, body: str) -> str:
        """Create a pull request via GitHub REST API."""
        if not self.github_token:
            logger.warning("GITHUB_TOKEN not set. Simulating PR creation.")
            return f"https://github.com/{self.repo_full_name}/pull/mock"
            
        url = f"https://api.github.com/repos/{self.repo_full_name}/pulls"
        headers = {
            "Authorization": f"Bearer {self.github_token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        # Determine base branch (usually main or master)
        base_branch = "main"
        if "master" in [ref.name for ref in self.repo.heads]:
            base_branch = "master"
            
        payload = {
            "title": title,
            "body": body,
            "head": branch_name,
            "base": base_branch
        }
        
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 201:
            pr_data = response.json()
            logger.info(f"Created PR: {pr_data.get('html_url')}")
            return pr_data.get('html_url')
        else:
            logger.error(f"Failed to create PR: {response.text}")
            return f"https://github.com/{self.repo_full_name}/pull/failed-to-create"

    def execute_workflow(self, files_by_display_name: Dict[str, str], commit_message: str, pr_title: str, pr_body: str) -> Tuple[str, str, str]:
        """
        Executes the full git workflow: branch, write, commit, push, PR.
        Returns (branch_name, commit_hash, pr_url)
        """
        branch_name = self.create_branch()
        self.write_terraform_files(files_by_display_name)
        commit_hash = self.commit_files(message=commit_message)
        self.push_branch(branch_name)
        pr_url = self.create_pull_request(branch_name, pr_title, pr_body)
        
        return branch_name, commit_hash, pr_url

    def get_workflow_runs(self) -> Dict:
        """Fetch recent workflow runs from GitHub Actions API."""
        url = f"https://api.github.com/repos/{self.repo_full_name}/actions/runs"
        headers = {"Accept": "application/vnd.github.v3+json"}
        if self.github_token:
            headers["Authorization"] = f"Bearer {self.github_token}"

        try:
            res = requests.get(url, headers=headers, timeout=10)
            if res.status_code == 200:
                return res.json()
        except Exception as e:
            logger.error(f"Error fetching workflow runs: {e}")
        return {"workflow_runs": []}

    def get_run_jobs(self, run_id: int) -> Dict:
        """Fetch job steps for a specific workflow run."""
        url = f"https://api.github.com/repos/{self.repo_full_name}/actions/runs/{run_id}/jobs"
        headers = {"Accept": "application/vnd.github.v3+json"}
        if self.github_token:
            headers["Authorization"] = f"Bearer {self.github_token}"

        try:
            res = requests.get(url, headers=headers, timeout=10)
            if res.status_code == 200:
                return res.json()
        except Exception as e:
            logger.error(f"Error fetching run jobs for run {run_id}: {e}")
        return {"jobs": []}

    def get_deployment_status(self) -> Dict:
        """
        Retrieves real-time workflow state and deployment progress from GitHub Actions.
        Returns detailed status dictionary.
        """
        runs_data = self.get_workflow_runs()
        runs = runs_data.get("workflow_runs", [])

        if not runs:
            return {
                "found": False,
                "status": "no_runs",
                "stage": "Waiting for PR Merge & Push to Main",
                "conclusion": None,
                "duration_seconds": 0,
                "html_url": f"https://github.com/{self.repo_full_name}/actions",
                "steps": []
            }

        # Pick the latest run (or one for Automated GCP Deployment)
        latest_run = runs[0]
        for run in runs:
            if run.get("name") in ["Automated GCP Deployment", "Terraform GCP Deployment"]:
                latest_run = run
                break

        run_id = latest_run.get("id")
        status = latest_run.get("status")  # e.g., queued, in_progress, completed
        conclusion = latest_run.get("conclusion")  # e.g., success, failure, None
        html_url = latest_run.get("html_url")

        # Fetch step-by-step progress from jobs
        jobs_data = self.get_run_jobs(run_id)
        jobs = jobs_data.get("jobs", [])
        steps_info = []
        current_stage = "Workflow Started"

        if jobs:
            for step in jobs[0].get("steps", []):
                step_name = step.get("name")
                step_status = step.get("status")
                step_conclusion = step.get("conclusion")
                steps_info.append({
                    "name": step_name,
                    "status": step_status,
                    "conclusion": step_conclusion
                })

                if step_status == "in_progress":
                    current_stage = step_name
                elif step_status == "completed" and step_conclusion == "success":
                    current_stage = f"Completed: {step_name}"
                elif step_status == "completed" and step_conclusion == "failure":
                    current_stage = f"Failed: {step_name}"

        # Calculate duration
        created_at_str = latest_run.get("created_at")
        updated_at_str = latest_run.get("updated_at")
        duration = 0
        if created_at_str and updated_at_str:
            import datetime
            try:
                c_dt = datetime.datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))
                u_dt = datetime.datetime.fromisoformat(updated_at_str.replace("Z", "+00:00"))
                duration = int((u_dt - c_dt).total_seconds())
            except Exception:
                duration = 0

        return {
            "found": True,
            "run_id": run_id,
            "status": status,
            "conclusion": conclusion,
            "stage": current_stage,
            "duration_seconds": duration,
            "html_url": html_url,
            "steps": steps_info,
            "head_branch": latest_run.get("head_branch"),
            "head_sha": latest_run.get("head_sha", "")[:7],
            "created_at": created_at_str
        }

