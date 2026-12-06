"""
Author: Vasanth
🔹 utils.py
---------------------------------
Utility functions for cleaning output and error handling.
"""


import re
import shlex

# 1. Natural Language Command Parser
def parse_natural_language(prompt):
    prompt = prompt.lower().strip()

    patterns = [
        (r"(list|show|get).*instances",
         "gcloud compute instances list"),

        (r"(create|launch).*instance",
         "gcloud compute instances create"),

        (r"(list|show).*buckets",
         "gcloud storage buckets list"),

        (r"(create|make).*bucket",
         "gcloud storage buckets create"),

        (r"(list|show).*firewalls?",
         "gcloud compute firewall-rules list"),

        (r"(list|show).*projects",
         "gcloud projects list"),

        (r"(list|show).*networks",
         "gcloud compute networks list")
    ]

    for pattern, command in patterns:
        if re.search(pattern, prompt):
            return command

    return "Unable to identify the requested GCP operation."


# 2. Command Validation and Parameter Extraction
def validate_command(command):
    if not command.startswith("gcloud "):
        return False, "Invalid gcloud command."

    allowed_services = [
        "compute", "storage", "projects",
        "config", "services", "iam"
    ]

    parts = shlex.split(command)

    if len(parts) < 3:
        return False, "Incomplete gcloud command."

    if parts[1] not in allowed_services:
        return False, "Unsupported GCP service."

    if any(c in command for c in [";", "&&", "||", "|", "`", "$"]):
        return False, "Potentially unsafe command."

    return True, "Command validation successful."


# 3. Context-Aware Command Optimization
def optimize_command(command, context=None):
    context = context or {}

    # Add project ID if available
    if "project_id" in context and "--project" not in command:
        command += f" --project={context['project_id']}"

    # Add region if available
    if "region" in context and "--region" not in command:
        command += f" --region={context['region']}"

    # Add zone if available
    if "zone" in context and "--zone" not in command:
        command += f" --zone={context['zone']}"

    return command


# Main execution
def generate_gcloud_command(prompt, context=None):

    command = parse_natural_language(prompt)

    if command.startswith("Unable"):
        return command

    is_valid, message = validate_command(command)

    if not is_valid:
        return message

    command = optimize_command(command, context)

    return command
