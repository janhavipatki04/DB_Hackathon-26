import re


class TerraformValidator:
    """
    Basic Terraform validator.

    This is NOT terraform validate.
    It simply catches common mistakes before the human reviews the code.
    """

    def validate(self, filename: str, code: str):
        """
        Returns list of validation errors.
        Empty list = valid.
        """

        errors = []

        if not code.strip():
            errors.append("File is empty.")
            return errors

        # braces
        if code.count("{") != code.count("}"):
            errors.append("Unmatched curly braces.")

        # resource block
        if filename.endswith(".tf") and "resource" not in code:
            if "variable" not in code and "output" not in code:
                errors.append("No Terraform resource found.")

        # variable syntax
        if "variable" in code:
            variables = re.findall(r'variable\s+"([^"]+)"', code)

            for var in variables:
                if not var.strip():
                    errors.append("Invalid variable name.")

        # output syntax
        if "output" in code:
            outputs = re.findall(r'output\s+"([^"]+)"', code)

            for out in outputs:
                if not out.strip():
                    errors.append("Invalid output block.")

        return errors