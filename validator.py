import re
import json

OCCUPATION_VALID = {"Farmer", "Salaried", "Self-Employed", "Business", "Student", "Unemployed"}

class Validator:
    def __init__(self, schema_path="schemas/form_schema.json"):
        with open(schema_path, 'r') as f:
            self.schema = json.load(f)
        self.fields = self.schema.get("fields", [])

    def validate(self, mapped_data):
        errors = {}
        for field in self.fields:
            f_id  = field["id"]
            val   = mapped_data.get(f_id)

            if not val:
                if field.get("required", False):
                    errors[f_id] = "Missing required field."
                continue

            # Regex format check
            pattern = field.get("regex")
            if pattern and not re.match(pattern, str(val)):
                errors[f_id] = "Invalid format."
                continue

            # Occupation enum check
            if f_id == "occupation_type" and val not in OCCUPATION_VALID:
                errors[f_id] = f"Must be one of: {', '.join(OCCUPATION_VALID)}."

            # num_dependents must be a non-negative integer
            if f_id == "num_dependents":
                try:
                    n = int(val)
                    if n < 0:
                        errors[f_id] = "Must be a non-negative number."
                except (ValueError, TypeError):
                    errors[f_id] = "Must be a whole number."

            # annual_income must be numeric
            if f_id == "annual_income":
                try:
                    float(str(val).replace(",", ""))
                except (ValueError, TypeError):
                    errors[f_id] = "Must be a numeric value."

        return errors