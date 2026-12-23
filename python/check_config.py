import boto3
import json
from datetime import datetime, UTC
from pathlib import Path

# Establish an AWS session using the local CLI profile
session = boto3.Session(profile_name='cloud-lab')

# Create an AWS Config client in the target region
config = session.client("config", region_name="us-east-1")

# Retrieve compliance evaluations for the S3 encryption rule
response = config.get_compliance_details_by_config_rule(
    ConfigRuleName="s3-bucket-server-side-encryption-enabled"
)

# Initialize a list to store resource-level compliance evidence
evaluations = []

for result in response["EvaluationResults"]:
    qualifier = result["EvaluationResultIdentifier"]["EvaluationResultQualifier"]

    # Extract the nested resource identification dictionary
    resource_id = qualifier["ResourceId"]
    compliance_status = result["ComplianceType"]

    # Extract the resource identifier and compliance status
    print("Resource:", resource_id)
    print("Compliance:", compliance_status)

    # Add each resource's compliance evidence to the list
    evaluations.append({
        "resource_id": resource_id,
        "resource_type": qualifier["ResourceType"],
        "compliance_status": compliance_status,
        "result_recorded_time": result["ResultRecordedTime"].isoformat()
    })

# Build the evidence dictionary with collection metadata and results
evidence = {
    "timestamp": datetime.now(UTC).isoformat(),
    "config_rule": "s3-bucket-server-side-encryption-enabled",
    "region": "us-east-1",
    "evaluation_count": len(evaluations),
    
    # Identify whether additional evaluation pages are available
    "has_more_results": bool(response.get("NextToken")),
    "evaluations": evaluations
}

# Set the output file location relative to this Python script
output_path = Path(__file__).parent / "config_evidence.json"

# Save the collected evidence as a formatted JSON file
with open(output_path, "w") as file:
    json.dump(evidence, file, indent=4)