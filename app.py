import json
import os
import streamlit as st
from PIL import Image

from agents.configuration_agent import ConfigurationAgent
from agents.observer_agent import ObserverAgent
from agents.vision_agent import VisionAgent
from utils.resource_normalizer import normalize_resources
from utils.validators import validate_resource_config
from workflows.langgraph_workflow import run_langgraph_workflow

st.set_page_config(
    page_title="Enterprise Cloud Copilot",
    page_icon="☁️",
    layout="wide"
)

# Directory creation for uploads and generated artifacts
UPLOAD_DIR = os.path.join("generated", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs("generated", exist_ok=True)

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

# Step Navigation Progress Bar (6 Steps)
steps = [
    "Step 1: Upload",
    "Step 2: Detect Resources",
    "Step 3: Configure",
    "Step 4: Review Infrastructure",
    "Step 5: Execution Planning",
    "Step 6: Approve Execution Plan"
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
            c_dl, c_restart = st.columns([2, 2])
            with c_dl:
                st.download_button(
                    label="📥 Download JSON (execution_plan.json)",
                    data=json_str,
                    file_name="execution_plan.json",
                    mime="application/json",
                    type="primary",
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
                    st.rerun()

st.divider()
st.subheader("Observer Logs")

logs = observer.get_logs()
if logs:
    st.code("\n".join(logs), language="text")
else:
    st.info("No observer logs recorded yet.")