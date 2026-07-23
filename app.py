import json
import os
# pyrefly: ignore [missing-import]
import streamlit as st
# pyrefly: ignore [missing-import]
from PIL import Image

from agents.configuration_agent import ConfigurationAgent
from agents.observer_agent import ObserverAgent
from agents.vision_agent import VisionAgent
from utils.resource_normalizer import normalize_resources
from utils.validators import validate_resource_config
from workflows.langgraph_workflow import run_langgraph_workflow
from agents.terraform_ai_agent import TerraformAIAgent
from agents.terraform_validator import TerraformValidator
from agents.github_agent import GitHubAgent

st.set_page_config(
    page_title="Enterprise Cloud Copilot",
    page_icon="☁️",
    layout="wide"
)

# Directory creation for uploads and generated artifacts
UPLOAD_DIR = os.path.join("generated", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs("generated", exist_ok=True)
os.makedirs("terraform", exist_ok=True)

# Initialize Agents
observer = ObserverAgent()
config_agent = ConfigurationAgent()

st.title("Enterprise Cloud Copilot")
st.caption("AI-Powered Cloud Infrastructure Automation & Specification Engine")

# Session state initialization
if "current_step" not in st.session_state:
    st.session_state.current_step = 1

if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = None

if "approved_resources" not in st.session_state:
    st.session_state.approved_resources = None

if "resource_configs" not in st.session_state:
    st.session_state.resource_configs = {}

if "spec_json" not in st.session_state:
    st.session_state.spec_json = None

if "langgraph_execution_steps" not in st.session_state:
    st.session_state.langgraph_execution_steps = None

if "execution_plan_approved" not in st.session_state:
    st.session_state.execution_plan_approved = False

if "terraform_generated" not in st.session_state:
    st.session_state.terraform_generated = False

if "terraform_files" not in st.session_state:
    st.session_state.terraform_files = {}

if "terraform_approved_files" not in st.session_state:
    st.session_state.terraform_approved_files = {}

if "terraform_generation_errors" not in st.session_state:
    st.session_state.terraform_generation_errors = []

if "logged_observer_stages" not in st.session_state:
    st.session_state.logged_observer_stages = set()

# Step Navigation Progress Bar (8 Steps)
steps = [
    "Step 1: Upload",
    "Step 2: Detect Resources",
    "Step 3: Configure",
    "Step 4: Review Infrastructure",
    "Step 5: Execution Planning",
    "Step 6: Approve Execution Plan",
    "Step 7: Generate Terraform",
    "Step 8: Deployment Dashboard"
]

step_cols = st.columns(len(steps))
for idx, step_title in enumerate(steps, start=1):
    with step_cols[idx - 1]:
        if idx == st.session_state.current_step:
            st.info(f"👉 **{step_title}**")
        elif idx < st.session_state.current_step:
            st.success(f"✅ {step_title}")
        else:
            st.caption(f"⚪ {step_title}")

st.divider()

# ==============================================================================
# STEP 1: Upload Architecture
# ==============================================================================
if st.session_state.current_step == 1:
    st.subheader("Step 1: Upload Architecture Diagram")
    
    col1, col2 = st.columns([1, 1], gap="large")
    
    with col1:
        uploaded_file = st.file_uploader(
            "Upload Cloud Architecture Diagram",
            type=["png", "jpg", "jpeg", "webp"]
        )

        saved_image_path = None
        if uploaded_file is not None:
            try:
                saved_image_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
                with open(saved_image_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                st.image(saved_image_path, caption=f"Uploaded Diagram ({uploaded_file.name})", use_container_width=True)
            except Exception as e:
                st.error(f"Image loading failure: {str(e)}")
                observer.log(f"Image Loading Failure: {str(e)}")

        analyze_button = st.button(
            "Analyze Architecture",
            type="primary",
            disabled=(saved_image_path is None),
            use_container_width=True
        )

        if analyze_button and saved_image_path is not None:
            observer.clear_logs()
            observer.log("Image Uploaded")
            observer.log("Vision Started")

            st.session_state.approved_resources = None
            st.session_state.resource_configs = {}
            st.session_state.spec_json = None
            st.session_state.langgraph_execution_steps = None
            st.session_state.execution_plan_approved = False

            try:
                with st.spinner("Analyzing architecture diagram with Gemini Vision..."):
                    vision_agent = VisionAgent()
                    analysis = vision_agent.analyze_architecture(saved_image_path)
                    observer.log("Gemini Response Received")

                    observer.log("Normalizing Resources")
                    normalized_resources = normalize_resources(analysis.get("resources", []))

                    resource_count = len(normalized_resources)
                    observer.log(f"{resource_count} Resources Detected")

                    st.session_state.analysis_results = {
                        "architecture_name": analysis.get("architecture_name", "Cloud Architecture Diagram"),
                        "resources": normalized_resources,
                        "model": analysis.get("model", "gemini-3.5-flash"),
                        "processing_time": analysis.get("processing_time", 0.0)
                    }
                    st.session_state.current_step = 2
                    st.rerun()
            except Exception as e:
                st.error(f"Gemini API failure: {str(e)}")
                observer.log(f"Error: {str(e)}")
                st.session_state.analysis_results = None

    with col2:
        st.info("Upload an architecture diagram and click **Analyze Architecture** to advance to Step 2.")

# ==============================================================================
# STEP 2: Detected Resources
# ==============================================================================
elif st.session_state.current_step == 2:
    st.subheader("Step 2: Select & Approve Detected Resources")

    results = st.session_state.analysis_results
    if not results:
        st.warning("No analysis results found. Please return to Step 1.")
        if st.button("⬅ Back to Upload"):
            st.session_state.current_step = 1
            st.rerun()
    else:
        st.markdown(f"### 📑 {results['architecture_name']}")
        st.caption(f"Model: `{results['model']}` | Processing Time: `{results['processing_time']}s`")
        st.divider()

        resources = results.get("resources", [])
        if not resources:
            st.info("No cloud resources detected in the diagram.")
        else:
            checked_resources = []
            for idx, res in enumerate(resources):
                chk_key = f"res_check_{idx}_{res.get('service', '')}"
                with st.container(border=True):
                    is_checked = st.checkbox(
                        f"**{res['service']}**",
                        value=True,
                        key=chk_key
                    )
                    c1, c2 = st.columns([3, 2])
                    with c1:
                        st.markdown(f"**Reason:** {res['reason']}")
                    with c2:
                        st.markdown(f"**Plugin:** `{res['plugin']}`")
                        st.markdown(f"**Count:** `{res['count']}`")
                        confidence_pct = int(res['confidence'] * 100) if res['confidence'] <= 1.0 else int(res['confidence'])
                        st.markdown(f"**Confidence:** `{confidence_pct}%`")

                if is_checked:
                    checked_resources.append(res)

            st.divider()
            c_back, c_approve = st.columns([1, 3])
            with c_back:
                if st.button("⬅ Re-Upload Diagram", use_container_width=True):
                    st.session_state.current_step = 1
                    st.rerun()

            with c_approve:
                if st.button("Approve Selected Resources", type="primary", use_container_width=True):
                    st.session_state.approved_resources = checked_resources
                    observer.log("Approved Resources Received")
                    observer.log("Generating Forms")

                    # Initialize default configs for newly approved resources
                    for r_idx, res in enumerate(checked_resources):
                        if r_idx not in st.session_state.resource_configs:
                            st.session_state.resource_configs[r_idx] = config_agent.get_default_config(res["plugin"])

                    st.session_state.current_step = 3
                    st.rerun()

# ==============================================================================
# STEP 3: Configure Infrastructure (Dynamic Forms)
# ==============================================================================
elif st.session_state.current_step == 3:
    st.subheader("Step 3: Configure Infrastructure Details")
    st.write("Fill in the required configuration parameters for each approved GCP resource.")

    approved = st.session_state.approved_resources
    if not approved:
        st.warning("No resources were approved. Please return to Step 2.")
        if st.button("⬅ Back to Step 2"):
            st.session_state.current_step = 2
            st.rerun()
    else:
        # Render dynamic form for each approved resource
        for idx, res in enumerate(approved):
            plugin = res["plugin"]
            schema = config_agent.get_schema(plugin)

            with st.expander(f"📦 Resource {idx+1}: {res['service']} ({plugin})", expanded=True):
                current_cfg = st.session_state.resource_configs.get(idx, config_agent.get_default_config(plugin))
                updated_cfg = {}

                form_cols = st.columns(2)
                for f_idx, field in enumerate(schema["fields"]):
                    col_target = form_cols[f_idx % 2]
                    f_key = field["key"]
                    f_label = field["label"]
                    f_type = field["type"]
                    f_val = current_cfg.get(f_key, field.get("default"))

                    widget_key = f"form_{idx}_{f_key}"

                    with col_target:
                        if f_type == "text":
                            updated_cfg[f_key] = st.text_input(f_label, value=str(f_val), key=widget_key)
                        elif f_type == "select":
                            opts = field.get("options", [])
                            default_idx = opts.index(f_val) if f_val in opts else 0
                            updated_cfg[f_key] = st.selectbox(f_label, options=opts, index=default_idx, key=widget_key)
                        elif f_type == "number":
                            updated_cfg[f_key] = st.number_input(
                                f_label,
                                value=int(f_val),
                                min_value=field.get("min", 0),
                                max_value=field.get("max", 100000),
                                key=widget_key
                            )
                        elif f_type == "checkbox":
                            updated_cfg[f_key] = st.checkbox(f_label, value=bool(f_val), key=widget_key)

                st.session_state.resource_configs[idx] = updated_cfg

        st.divider()
        c_back, c_next = st.columns([1, 3])
        with c_back:
            if st.button("⬅ Back to Resource Selection", use_container_width=True):
                st.session_state.current_step = 2
                st.rerun()

        with c_next:
            if st.button("Validate & Review Infrastructure", type="primary", use_container_width=True):
                observer.log("Validation Started")
                
                all_valid = True
                validation_errors = []

                for idx, res in enumerate(approved):
                    cfg = st.session_state.resource_configs[idx]
                    errs = validate_resource_config(res["plugin"], cfg)
                    if errs:
                        all_valid = False
                        for err in errs:
                            validation_errors.append(f"**{res['service']}**: {err}")
                    else:
                        observer.log(f"{res['service']} Configuration Completed")

                if not all_valid:
                    st.error("Validation Failed! Please resolve the following issues:")
                    for err in validation_errors:
                        st.markdown(f"- {err}")
                else:
                    observer.log("Validation Successful")
                    observer.log("Generating Review Page")
                    st.session_state.current_step = 4
                    st.rerun()

# ==============================================================================
# STEP 4: Review Infrastructure
# ==============================================================================
elif st.session_state.current_step == 4:
    st.subheader("Step 4: Review Infrastructure Configuration")
    st.write("Verify every configured value before final approval.")

    approved = st.session_state.approved_resources
    configs = st.session_state.resource_configs

    if not approved or not configs:
        st.warning("No configuration data found. Please return to Step 3.")
        if st.button("⬅ Back to Forms"):
            st.session_state.current_step = 3
            st.rerun()
    else:
        for idx, res in enumerate(approved):
            cfg = configs.get(idx, {})
            with st.expander(f"🔍 {res['service']} ({res['plugin']})", expanded=True):
                c1, c2 = st.columns(2)
                keys = list(cfg.keys())
                mid = (len(keys) + 1) // 2
                
                with c1:
                    for k in keys[:mid]:
                        st.markdown(f"**{k.replace('_', ' ').title()}:** `{cfg[k]}`")
                with c2:
                    for k in keys[mid:]:
                        st.markdown(f"**{k.replace('_', ' ').title()}:** `{cfg[k]}`")

        st.divider()
        c_edit, c_approve = st.columns([1, 3])
        
        with c_edit:
            if st.button("Edit Configuration", use_container_width=True):
                st.session_state.current_step = 3
                st.rerun()

        with c_approve:
            if st.button("Final Approval", type="primary", use_container_width=True):
                observer.log("Infrastructure Approved")
                observer.log("Generating Infrastructure Specification")

                spec_resources = []
                for idx, res in enumerate(approved):
                    spec_resources.append({
                        "service": res["service"],
                        "plugin": res["plugin"],
                        "configuration": configs.get(idx, {})
                    })

                spec_data = {
                    "project": {
                        "created_by": "Enterprise Cloud Copilot",
                        "status": "Approved"
                    },
                    "resources": spec_resources
                }

                spec_file_path = os.path.join("generated", "infrastructure_spec.json")
                with open(spec_file_path, "w", encoding="utf-8") as f:
                    json.dump(spec_data, f, indent=2)

                st.session_state.spec_json = spec_data
                observer.log("Infrastructure Specification Ready")

                st.session_state.current_step = 5
                st.rerun()

# ==============================================================================
# STEP 5: Execution Planning (LangGraph Workflow Execution)
# ==============================================================================
elif st.session_state.current_step == 5:
    st.subheader("Step 5: Execution Planning (LangGraph)")
    st.info("Running LangGraph workflow: Planner ➔ Dependency Analyzer ➔ Plugin Selector ➔ Execution Planner ➔ Observer")

    spec_file_path = os.path.join("generated", "infrastructure_spec.json")
    if not os.path.exists(spec_file_path):
        st.error("Infrastructure specification not found. Please return to Step 4.")
        if st.button("⬅ Back to Step 4"):
            st.session_state.current_step = 4
            st.rerun()
    else:
        with st.spinner("Executing LangGraph planning graph..."):
            final_state = run_langgraph_workflow(spec_path=spec_file_path, observer=observer)
            st.session_state.langgraph_execution_steps = final_state.get("execution_steps", [])

        st.success("Execution planning workflow completed successfully!")
        st.session_state.current_step = 6
        st.rerun()

# ==============================================================================
# STEP 6: Approve Execution Plan (Human Review UI)
# ==============================================================================
elif st.session_state.current_step == 6:
    st.subheader("Step 6: Approve Execution Plan (Human Review)")
    st.write("Review the ordered deployment steps generated by LangGraph.")

    execution_steps = st.session_state.langgraph_execution_steps
    if not execution_steps:
        st.warning("No execution plan steps found. Please re-run planning.")
        if st.button("⬅ Back to Review Infrastructure"):
            st.session_state.current_step = 4
            st.rerun()
    else:
        st.markdown("### 📋 Deployment Steps Order")
        for step in execution_steps:
            with st.container(border=True):
                c1, c2 = st.columns([1, 4])
                with c1:
                    st.markdown(f"## Step {step['step']}")
                with c2:
                    st.markdown(f"#### 🚀 {step['service']} (`{step['plugin']}`)")
                    if step.get("prerequisites"):
                        st.markdown(f"**Prerequisites:** `{', '.join(step['prerequisites'])}`")
                    else:
                        st.markdown("**Prerequisites:** `None (Base Infrastructure)`")

        st.divider()
        c_back, c_approve = st.columns([1, 3])

        with c_back:
            if st.button("⬅ Back", use_container_width=True):
                st.session_state.current_step = 4
                st.rerun()

        with c_approve:
            if st.button("Approve Execution Plan", type="primary", use_container_width=True):
                st.session_state.execution_plan_approved = True

                # Generate and save execution_plan.json
                exec_plan_data = {
                    "execution": [
                        {
                            "step": step["step"],
                            "plugin": step["plugin"],
                            "service": step["service"],
                            "configuration": step.get("configuration", {})
                        }
                        for step in execution_steps
                    ]
                }

                exec_file_path = os.path.join("generated", "execution_plan.json")
                with open(exec_file_path, "w", encoding="utf-8") as f:
                    json.dump(exec_plan_data, f, indent=2)

                st.session_state.execution_plan_data = exec_plan_data

    if st.session_state.execution_plan_approved:
        st.divider()
        st.success("🎉 Execution Plan Approved and saved to `generated/execution_plan.json`!")
        
        plan_data = st.session_state.get("execution_plan_data")
        if not plan_data and os.path.exists(os.path.join("generated", "execution_plan.json")):
            with open(os.path.join("generated", "execution_plan.json"), "r", encoding="utf-8") as f:
                plan_data = json.load(f)

        if plan_data:
            st.json(plan_data)
            json_str = json.dumps(plan_data, indent=2)

            st.divider()
            c_dl, c_restart, c_next = st.columns([1.5, 1.5, 2])
            with c_dl:
                st.download_button(
                    label="📥 Download JSON (execution_plan.json)",
                    data=json_str,
                    file_name="execution_plan.json",
                    mime="application/json",
                    type="secondary",
                    use_container_width=True
                )
            with c_restart:
                if st.button("🔄 Start New Architecture Review", use_container_width=True):
                    st.session_state.current_step = 1
                    st.session_state.analysis_results = None
                    st.session_state.approved_resources = None
                    st.session_state.resource_configs = {}
                    st.session_state.spec_json = None
                    st.session_state.langgraph_execution_steps = None
                    st.session_state.execution_plan_approved = False
                    st.session_state.terraform_generated = False
                    st.session_state.terraform_files = {}
                    st.session_state.terraform_approved_files = {}
                    st.session_state.terraform_generation_errors = []
                    st.rerun()
            with c_next:
                if st.button("Generate Terraform ➔", type="primary", use_container_width=True):
                    st.session_state.current_step = 7
                    st.rerun()

# ==============================================================================
# STEP 7: Generate Terraform (AI & Validation)
# ==============================================================================
elif st.session_state.current_step == 7:
    st.subheader("Step 7: AI Terraform Generation & Review")
    st.write("Generate, review, edit, and approve Terraform configurations.")

    plan_file = os.path.join("generated", "execution_plan.json")
    spec_file = os.path.join("generated", "infrastructure_spec.json")

    if not os.path.exists(plan_file) or not os.path.exists(spec_file):
        st.error("Missing required specification or plan files. Please return to Step 6.")
        if st.button("⬅ Back to Step 6"):
            st.session_state.current_step = 6
            st.rerun()
    else:
        # Generation Trigger
        if not st.session_state.terraform_generated:
            if st.button("🤖 Generate Terraform Code", type="primary", use_container_width=True):
                with st.spinner("Gemini AI is generating Terraform..."):
                    observer.log("Terraform AI Agent Started")
                    tf_agent = TerraformAIAgent(spec_path=spec_file, exec_plan_path=plan_file)
                    generated_files = tf_agent.generate_terraform(observer=observer)
                    
                    observer.log("Terraform Generation Completed. Validating...")
                    tf_validator = TerraformValidator()
                    
                    # Store generated files in session state to allow editing
                    st.session_state.terraform_files = generated_files
                    
                    # Validate all files
                    validation_errors = []

                    flat_files = {}
                    plugin_to_service = {}

                    for plugin_name, service_data in generated_files.items():
                        service = service_data["service_name"]
                        plugin_to_service[plugin_name] = service
                        
                        for filename, code in service_data["files"].items():
                            display_name = f"{plugin_name}/{filename}"
                            flat_files[display_name] = code
                            
                            errors = tf_validator.validate(display_name, code)
                            if errors:
                                for err in errors:
                                    validation_errors.append(f"{display_name}: {err}")

                    st.session_state.terraform_files = flat_files
                    st.session_state.plugin_to_service = plugin_to_service
                    st.session_state.terraform_generation_errors = validation_errors

                    st.session_state.terraform_approved_files = {
                        filename: False
                        for filename in flat_files.keys()
                    }

                    st.session_state.terraform_generated = True
                observer.log("Terraform Review Started")
                st.rerun()
        
        # Terraform Explorer UI
        if st.session_state.get("pr_creation_triggered"):
            st.markdown("### 🚀 GitHub Integration")
            with st.spinner("Executing GitHub GitOps Workflow..."):
                observer.log("GitHub Agent Started")
                gh_agent = GitHubAgent()
                
                observer.log("Creating Branch")
                observer.log("Uploading Terraform")
                observer.log("Creating Commit")
                observer.log("Pushing Branch")
                observer.log("Creating Pull Request")
                
                try:
                    branch, commit_hash, pr_url = gh_agent.execute_workflow(
                        st.session_state.terraform_files,
                        commit_message="Add generated Terraform configuration",
                        pr_title="Automated Terraform Infrastructure Update",
                        pr_body="This PR contains automatically generated Terraform files."
                    )
                    observer.log("Pull Request Ready")
                    st.session_state.pr_details = {
                        "branch": branch,
                        "commit": commit_hash,
                        "url": pr_url
                    }
                    st.session_state.pr_creation_triggered = False
                    st.session_state.pr_created = True
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to create PR: {e}")
                    if st.button("Retry"):
                        st.session_state.pr_creation_triggered = False
                        st.rerun()
                    st.stop()
                    
        elif st.session_state.get("pr_created"):
            pr_details = st.session_state.pr_details
            st.success("✅ Pull Request Created Successfully")
            st.write(f"**Branch:** `{pr_details['branch']}`")
            st.write(f"**Commit:** `{pr_details['commit']}`")
            st.write(f"**Pull Request:** {pr_details['url']}")
            st.link_button("Open Pull Request", pr_details['url'])
            
        elif st.session_state.terraform_generated:
            st.markdown("### 📂 Terraform Explorer")
            
            if st.session_state.terraform_generation_errors:
                st.warning("⚠️ Validation Warnings/Errors Detected in Generated Code:")
                for err in st.session_state.terraform_generation_errors:
                    st.markdown(f"- `{err}`")
            
            tf_files = st.session_state.terraform_files
            file_names = list(tf_files.keys())
            
            if not file_names:
                st.info("No Terraform files were generated.")
            else:
                total_files = len(tf_files)
                approved_files_count = sum(1 for val in st.session_state.terraform_approved_files.values() if val)
                
                st.markdown("#### Terraform Review")
                st.write(f"**Approved Files:** {approved_files_count} / {total_files}")
                st.progress(approved_files_count / total_files if total_files > 0 else 0.0)
                
                st.divider()

                plugins = {}
                for display_name in tf_files.keys():
                    plugin = display_name.split("/")[0]
                    filename = display_name.split("/")[1]
                    if plugin not in plugins:
                        plugins[plugin] = []
                    plugins[plugin].append(filename)
                
                for plugin, filenames in plugins.items():
                    service_name = st.session_state.plugin_to_service.get(plugin, plugin)
                    with st.expander(service_name, expanded=False):
                        selected_filename = st.selectbox(
                            "Select File",
                            options=filenames,
                            format_func=lambda x: f"{'✅' if st.session_state.terraform_approved_files.get(f'{plugin}/{x}') else '✏️'} {x}",
                            key=f"select_{plugin}"
                        )
                        
                        display_name = f"{plugin}/{selected_filename}"
                        current_code = tf_files[display_name]
                        
                        st.markdown("---")
                        st.markdown("Terraform Editor")
                        
                        edited_code = st.text_area(
                            "resource code",
                            value=current_code,
                            height=400,
                            key=f"editor_{display_name}",
                            label_visibility="collapsed"
                        )
                        
                        if st.button("Save Changes", key=f"save_{display_name}"):
                            st.session_state.terraform_files[display_name] = edited_code
                            st.success(f"Saved `{selected_filename}` in memory.")
                            
                        is_approved = st.session_state.terraform_approved_files.get(display_name, False)
                        new_approval_status = st.checkbox(
                            "Approve this file",
                            value=is_approved,
                            key=f"approve_{display_name}"
                        )
                        
                        if new_approval_status != is_approved:
                            st.session_state.terraform_approved_files[display_name] = new_approval_status
                            st.rerun()
                            
                        st.markdown("---")
                        if st.button(f"Accept All {service_name} Files", key=f"accept_all_{plugin}"):
                            for fname in filenames:
                                st.session_state.terraform_approved_files[f"{plugin}/{fname}"] = True
                            observer.log(f"{service_name} Approved")
                            st.rerun()

            st.divider()
            
            # Final Approval Section
            all_approved = all(st.session_state.terraform_approved_files.values()) if file_names else False
            
            if st.button("Accept All Terraform", use_container_width=True):
                for key in st.session_state.terraform_approved_files:
                    st.session_state.terraform_approved_files[key] = True
                st.rerun()

            c_regen, c_final = st.columns([1, 2])
            
            with c_regen:
                if st.button("🔄 Regenerate All", use_container_width=True):
                    st.session_state.terraform_generated = False
                    st.session_state.terraform_files = {}
                    st.session_state.terraform_approved_files = {}
                    st.session_state.terraform_generation_errors = []
                    st.rerun()
                    
            with c_final:
                if st.button(
                    "Approve & Create Pull Request",
                    type="primary",
                    disabled=not all_approved,
                    use_container_width=True
                ):
                    st.session_state.pr_creation_triggered = True
                    st.rerun()

st.divider()
st.subheader("Observer Logs")

logs = observer.get_logs()
if logs:
    st.code("\n".join(logs), language="text")
else:
    st.info("No observer logs recorded yet.")