"""Terraform Validator module checking syntax, duplicate resources, missing variables, and empty files."""

import re
from typing import Any, Dict, List


class TerraformValidator:
    """Agent that performs static analysis and validation on generated Terraform HCL files."""

    def validate_terraform_set(self, generated_results: Dict[str, Dict[str, Any]], observer: Any = None) -> Dict[str, Any]:
        """
        Validate all generated Terraform files across services.
        """
        if observer:
            observer.log("Validation Started")

        errors: List[str] = []
        warnings: List[str] = []

        declared_resources = set()

        for plugin, item in generated_results.items():
            service_name = item.get("service_name", plugin)
            files = item.get("files", {})

            if not files:
                errors.append(f"{service_name} ({plugin}): No Terraform files generated.")
                continue

            for filename, content in files.items():
                file_id = f"{plugin}/{filename}"

                # 1. Check for empty files
                if not content or not content.strip():
                    errors.append(f"{file_id}: File is empty.")
                    continue

                # 2. Check for unbalanced braces
                open_braces = content.count("{")
                close_braces = content.count("}")
                if open_braces != close_braces:
                    errors.append(f"{file_id}: Unbalanced braces ({open_braces} open, {close_braces} close).")

                # 3. Check for duplicate resource definitions
                resource_matches = re.findall(r'resource\s+"([^"]+)"\s+"([^"]+)"', content)
                for res_type, res_name in resource_matches:
                    res_key = f"{res_type}.{res_name}"
                    if res_key in declared_resources:
                        errors.append(f"{file_id}: Duplicate resource declaration '{res_key}'.")
                    else:
                        declared_resources.add(res_key)

                # 4. Check for variable references vs declarations in variables.tf
                if filename == "main.tf":
                    var_refs = set(re.findall(r'var\.([a-zA-Z0-9_-]+)', content))
                    vars_content = files.get("variables.tf", "")
                    declared_vars = set(re.findall(r'variable\s+"([^"]+)"', vars_content))

                    missing_vars = var_refs - declared_vars
                    if missing_vars:
                        for mv in missing_vars:
                            errors.append(f"{file_id}: Referenced variable 'var.{mv}' is not declared in variables.tf.")

        is_valid = len(errors) == 0

        if observer and is_valid:
            observer.log("Validation Successful")
            observer.log("Waiting For Human Review")

        return {
            "valid": is_valid,
            "errors": errors,
            "warnings": warnings,
            "total_files_checked": sum(len(item.get("files", {})) for item in generated_results.values())
        }
