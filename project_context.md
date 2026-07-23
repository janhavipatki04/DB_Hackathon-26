# Enterprise Cloud Copilot

## AI-Powered Infrastructure Generation using Vision AI + LangGraph + Terraform + GitHub

---

# Project Goal

Enterprise Cloud Copilot is an AI-powered Infrastructure-as-Code assistant for Google Cloud Platform.

A user uploads a GCP architecture diagram.

The system automatically:

- Detects GCP resources using Gemini Vision
- Lets the user approve detected services
- Collects infrastructure configuration through dynamic forms
- Generates an infrastructure specification
- Plans deployment order using LangGraph
- Generates production-ready Terraform using AI
- Validates Terraform
- Allows complete human review and editing
- Creates a GitHub Pull Request
- (Next Phase) Uses GitHub Actions to deploy infrastructure to GCP

The entire project follows a strict Human-in-the-Loop workflow.

---

# Technology Stack

## Frontend

- Streamlit

## Backend

- Python

## AI

- Gemini 3.5 Flash

## Multi-Agent Framework

- LangGraph

## IaC

- Terraform

## Cloud

- Google Cloud Platform

## CI/CD

- GitHub Actions (Next Phase)

## Version Control

- GitHub

---

# Overall Workflow

Architecture Image

↓

Vision Agent

↓

Detected Resources

↓

Human Approval

↓

Dynamic Configuration Forms

↓

Infrastructure Review

↓

Generate infrastructure_spec.json

↓

LangGraph Workflow

↓

Execution Planning

↓

Generate execution_plan.json

↓

Terraform AI Agent

↓

Terraform Validator

↓

Terraform Explorer

↓

Human Review

↓

GitHub Agent

↓

Create Branch

↓

Commit Terraform

↓

Create Pull Request

↓

Human PR Review

↓

GitHub Merge

↓

GitHub Actions (Next Phase)

↓

terraform fmt

↓

terraform validate

↓

terraform plan

↓

(terraform apply in future)

---

# Human-in-the-Loop Checkpoints

## Approval 1

Approve detected cloud resources.

---

## Approval 2

Approve infrastructure configuration.

---

## Approval 3

Approve execution plan.

---

## Approval 4

Review and approve every generated Terraform file.

The user may:

- Edit code
- Save edits
- Approve file

---

## Approval 5

Approve Pull Request on GitHub.

---

# Current Project Structure

project/

agents/

config.py

generated/

plugins/

prompts/

services/

terraform/

utils/

workflows/

app.py

---

# Folder Responsibilities

## agents/

Contains every intelligent agent.

Vision Agent

Observer Agent

Configuration Agent

Planner Agent

Dependency Agent

Plugin Selector

Execution Planner

Terraform AI Agent

Terraform Validator

GitHub Agent

---

## generated/

Stores generated artifacts.

generated/

uploads/

infrastructure_spec.json

execution_plan.json

---

## plugins/

One plugin per supported GCP service.

cloudrun_plugin/

cloudsql_plugin/

cloudstorage_plugin/

artifactregistry_plugin/

iam_plugin/

secretmanager_plugin/

loadbalancer_plugin/

memorystore_plugin/

vpc_plugin/

firebase_plugin/

logging_plugin/

---

## prompts/

Contains Gemini prompts.

vision_prompt.txt

terraform_prompt.txt

planner_prompt.txt

---

## terraform/

Generated Terraform code.

terraform/

cloudrun_plugin/

main.tf

variables.tf

outputs.tf

cloudsql_plugin/

main.tf

variables.tf

outputs.tf

...

---

# AI Agents

## Vision Agent

Input

Architecture image

Output

Detected GCP services

Uses

Gemini Vision

Responsibilities

- Detect resources
- Estimate confidence
- Explain detection reason

---

## Observer Agent

Central logging agent.

Tracks everything.

Example Logs

Image Uploaded

Vision Started

Gemini Response Received

Resources Normalized

Configuration Generated

Infrastructure Approved

LangGraph Started

Planner Finished

Terraform Generation Started

Terraform Validation Finished

GitHub Agent Started

Pull Request Created

Deployment Started (Future)

---

## Configuration Agent

Generates dynamic Streamlit forms.

Creates

infrastructure_spec.json

---

## Planner Agent

Reads

infrastructure_spec.json

Produces deployment order.

---

## Dependency Agent

Builds dependency graph.

Example

Cloud Run

depends on

Cloud SQL

IAM

Secret Manager

---

## Plugin Selector

Maps services to plugins.

Example

Cloud Run

↓

cloudrun_plugin

---

## Execution Planner

Produces

execution_plan.json

---

## Terraform AI Agent

Reads

execution_plan.json

Reads

infrastructure_spec.json

Generates Terraform.

Responsibilities

- Use Gemini if available
- Fall back to deterministic templates
- Generate plugin-specific Terraform files
- Never redesign infrastructure

---

## Terraform Validator

Checks generated Terraform.

Responsibilities

- Empty files
- Missing variables
- Missing provider blocks
- Invalid structure
- Duplicate resources
- Broken outputs

Returns validation report.

---

## GitHub Agent

Creates

- Feature Branch
- Commits
- Pushes Branch
- Creates Pull Request

Returns

- PR URL
- Branch Name
- Commit Hash

GitHub becomes the final review location.

---

# Supported Services

Cloud Run

Cloud SQL

Cloud Storage

IAM

Secret Manager

Artifact Registry

Load Balancer

VPC

Memorystore

Firebase Authentication

Cloud Logging

Unknown services handled using unknown_plugin.

Additional services can be added through plugins.

---

# Phase Status

## Phase 1

✅ Complete

Architecture Upload

Gemini Vision

Observer Logs

Resource Detection

Normalization

Human Approval

---

## Phase 2

✅ Complete

Dynamic Forms

Configuration Validation

Review Screen

Infrastructure Specification

Human Approval

---

## Phase 3

✅ Complete

LangGraph

Planner

Dependency Analyzer

Plugin Selector

Execution Planner

execution_plan.json

Execution Review

---

## Phase 4

✅ Complete

Terraform AI Agent

Terraform Validator

Terraform Explorer

Grouped Terraform Files

Human Editing

Save Changes

Approve Files

Fallback Template Generation

AI Generation

---

## Phase 5

🚧 In Progress

GitHub Agent

Create Branch

Commit Terraform

Push Branch

Create Pull Request

Redirect User to GitHub PR

Observer Integration

---

## Phase 6

Not Started

GitHub Actions

terraform fmt

terraform validate

terraform plan

(terraform apply later)

Live Deployment Status

Deployment Dashboard

---

# UI Workflow

Step 1

Upload Architecture

↓

Step 2

Detect Resources

↓

Step 3

Configure Infrastructure

↓

Step 4

Review Infrastructure

↓

Step 5

Execution Planning

↓

Step 6

Review Execution Plan

↓

Step 7

Terraform Explorer

↓

Approve Terraform

↓

Create GitHub Pull Request

↓

Open GitHub PR

↓

(Next Phase)

GitHub Actions Deployment

---

# Terraform Explorer Design

Service Selector

↓

Cloud Run

Cloud SQL

IAM

...

↓

File Selector

main.tf

variables.tf

outputs.tf

↓

Code Editor

↓

Save Changes

↓

Approve File

Each service maintains its own files.

Each file has an independent approval state.

Only after every file is approved is

Approve & Create Pull Request

enabled.

---

# Important Design Principles

1. AI never changes approved infrastructure.

2. Vision only detects resources.

3. LangGraph only plans execution.

4. Terraform AI only generates Terraform.

5. Validator only validates.

6. Human may edit every Terraform file.

7. Final review occurs on GitHub.

8. No deployment without GitHub approval.

9. Plugin architecture remains modular.

10. New GCP services should only require adding a plugin.

11. Every phase preserves Streamlit session_state.

12. Maintain backward compatibility.

---

# Instructions for AI Coding Assistant

Before making changes:

1. Read the complete project.
2. Preserve existing architecture.
3. Never rewrite completed phases.
4. Keep plugin architecture.
5. Keep code modular.
6. Use Python.
7. Use Streamlit.
8. Use LangGraph only for orchestration.
9. Preserve Human-in-the-Loop workflow.
10. Avoid unnecessary dependencies.
11. Complete only the requested phase.
12. Maintain backward compatibility.
13. Prefer incremental changes over rewrites.

---

# Current Status

✅ Phase 1 Complete

✅ Phase 2 Complete

✅ Phase 3 Complete

✅ Phase 4 Complete

✅ Phase 5 complete (GitHub Pull Request Automation)

⏳ Phase 6 Pending (GitHub Actions CI/CD & GCP Deployment)