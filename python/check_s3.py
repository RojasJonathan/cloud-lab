import boto3
import json
from datetime import datetime, UTC

# Loud our AWS CLI profile
session = boto3.Session()

# Create an S3 client
s3 = session.client("s3")

# Request a list of S3 buckets
response = s3.list_buckets()

# Display each bucket name
for bucket in response["Buckets"]:
    print(bucket["Name"])

# Select the S3 bucket we want to audit
bucket_name = "grc-cloud-lab-1afbb4f001dd19f5c3dabdacba"

# Request the bucket's versioning configuration
versioning = s3.get_bucket_versioning(Bucket=bucket_name)

# Extract the versioning status
status = versioning.get("Status", "Disabled")

# Display the result
print("Versioning status:", status)

if status== "Enabled":
    s3_001_result = "PASS"
else:
    s3_001_result = "FAIL"

print("Control S3-001:", s3_001_result)

# Retrive the bucket's public access block settings
public_access = s3.get_public_access_block(Bucket=bucket_name)

# Extract the configuration
config = public_access["PublicAccessBlockConfiguration"]

#Check whether all four protections are enabled
if all(config.values()):
    s3_002_result = "PASS"
else:
    s3_002_result = "FAIL"

print("Control S3-002:", s3_002_result)

#Retrieve the bucket's default encryption configuration
encryption_config = None
encryption_error = None

try:
    encryption = s3.get_bucket_encryption(Bucket=bucket_name)

    encryption_config = encryption["ServerSideEncryptionConfiguration"]

    # Extract the configured encryption algoritms
    algorithms = [
        rule["ApplyServerSideEncryptionByDefault"]["SSEAlgorithm"]
        for rule in encryption_config["Rules"]
    ]

    # Evaluate the encryption configuration
    allowed_algorithms = ["AES256", "aws:kms", "aws:kms:dsse"]

    if algorithms and all(
        algorithm in allowed_algorithms for algorithm in algorithms
    ):
        s3_003_result = "PASS"
    else:
        s3_003_result = "FAIL"

except s3.exceptions.ClientError as error:
    s3_003_result = "ERROR"
    encryption_error = str(error)

print("Control S3-003:", s3_003_result)

# Check current date and time
timestamp = datetime.now(UTC).isoformat()
print(timestamp)

# Store results in dictionary
evidence = {
    "bucket_name": bucket_name,
    "timestamp": timestamp,
    "versioning_status": status,
    "public_access_block": config,
    "default_encryption": encryption_config,
    "encryption_error": encryption_error,
    "control_results": {
        "S3-001": s3_001_result,
        "S3-002": s3_002_result,
        "S3-003": s3_003_result
    }
}

print(evidence)

# Store evidence dictionary in json
with open("evidence.json", "w") as file:
    json.dump(evidence, file, indent=4)