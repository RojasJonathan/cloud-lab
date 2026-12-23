# Cloud GRC Lab

A hands-on AWS security and compliance lab that combines infrastructure as code, policy as code, and automated control evidence collection. The project explores how cloud governance requirements translate into technical configurations, and how independently collected evidence can support continuous assurance.

**Current focus:** Comparing custom Python assessments with AWS Config managed rules, starting with Amazon S3.

> ### Start here
>
> - [Architecture](#architecture) — how the infrastructure and assessments connect.
> - [Control inventory](#control-inventory) — implemented checks and their coverage.
> - [Running the assessments](#running-the-assessments) — reproduce the evidence collection.
> - [AWS Config comparison](docs/aws-config-comparison.md) — criteria, evidence and the first manual reconciliation.
> - [Roadmap](#roadmap) — completed milestones and planned work.

## Architecture

```mermaid
flowchart TD
    GH["GitHub repository"] --> TF["HCP Terraform"]
    TF --> SP["Sentinel advisory policy"]
    SP --> |"Plan reviewed and applied"| S3["AWS S3 lab bucket"]
    S3 --> |"Configuration APIs"| PY["Custom Python / Boto3 assessment"]
    S3 --> |"Configuration changes"| CR["AWS Config recorder"]
    CR --> DC["Dedicated S3 evidence delivery bucket"]
    CR --> RULE["AWS Config encryption rule"]
    RULE --> CP["Python / Boto3 Config collector"]
    PY --> EJ["evidence.json"]
    CP --> CJ["config_evidence.json"]
    EJ --> MAN["Documented manual comparison"]
    CJ --> MAN
    EJ -.-> FUT["Planned: automated reconciliation"]
    CJ -.-> FUT
    FUT -.-> DASH["Planned: sanitized reporting / dashboards"]
```

Solid lines show current components and assessment flows. Dashed lines show planned features.

| Component | Role in the lab | Why it is used |
|---|---|---|
| Amazon Web Services (AWS) | Hosts the lab resources | Provides real cloud configurations and native security services to assess |
| Terraform / HCP Terraform | Provisions the initial S3 infrastructure | Makes infrastructure definitions repeatable and reviewable |
| HashiCorp Sentinel | Evaluates policy during Terraform plans | Explores policy-as-code governance before deployment; currently advisory, not a blocking gate |
| Python / Boto3 | Collects configuration and compliance evidence | Supports custom control logic, repeatable assessments and machine-readable results |
| AWS Config | Records S3 configurations and evaluates a managed rule | Provides an independent AWS-native compliance assessment for comparison |
| IAM | Restricts collector access | Separates read-only assessment activity from administrative configuration |
| GitHub Actions | Runs existing S3 evidence reporting workflows | Introduces repeatable CI-based assessment and artifact publication |
| GitHub | Versions code and documentation | Preserves changes and makes the portfolio reviewable |

## Control inventory

### Custom AWS assessments

| Control ID | Requirement | Assessment method | Latest confirmed baseline |
|---|---|---|---|
| S3-001 | Bucket versioning enabled | `get_bucket_versioning` | PASS |
| S3-002 | All four bucket-level Block Public Access settings enabled | `get_public_access_block` | PASS |
| S3-003 | Approved default server-side encryption algorithm | `get_bucket_encryption` | PASS |

The custom script currently evaluates one designated lab bucket. These results describe the observed configuration in the December 10, 2026 evidence baseline, not live compliance.

### AWS Config coverage

| Rule | Related control | Current status |
|---|---|---|
| `s3-bucket-server-side-encryption-enabled` | S3-003 | Enabled and evidence collection verified |
| `s3-bucket-versioning-enabled` | S3-001 | Planned |
| `s3-bucket-level-public-access-prohibited` | S3-002 | Candidate; criteria comparison required |
| `s3-default-encryption-kms` | Future KMS control | Planned |

On December 21, AWS Config's detective evaluation returned **COMPLIANT** for the original lab bucket, matching the earlier custom S3-003 **PASS** result. On December 23, the Config collector retrieved two compliant S3 resource evaluations with no additional results page indicated.

The assessments were performed at different times and are not proof of identical control coverage. The custom encryption check evaluates the configured algorithm, while the AWS Config rule also considers qualifying bucket policy conditions. See the [comparison workpaper](docs/aws-config-comparison.md).

### Risk-based control design

A passing configuration is not necessarily evidence of an effective control under all conditions. AWS has automatically applied baseline server-side encryption to new S3 object uploads since January 2023, so the default encryption check is primarily a learning and evidence-collection baseline. It does not establish that legacy objects are encrypted or that organization-specific KMS requirements are met.

Future testing will emphasize meaningful customer-managed requirements, such as KMS encryption, versioning and public access protections, with positive and negative test cases. Collection errors, missing evaluations and stale evidence must not be treated as passes.

## Repository layout

Selected paths:

```text
cloud-lab/
├── .github/workflows/              # Existing CI and reporting workflows
├── terraform/                      # Infrastructure-as-code definitions
├── docs/
│   └── aws-config-comparison.md    # Manual control comparison workpaper
├── python/
│   ├── check_s3.py                 # Custom S3 control assessments
│   ├── check_config.py             # AWS Config evaluation collector
│   ├── evidence.json              # Existing custom assessment evidence
│   └── config_evidence.json       # Generated locally; ignored by Git
├── .gitignore
└── README.md
```

Terraform and Sentinel are used to provision and assess the initial infrastructure. The paths above highlight the evidence-collection and documentation components rather than an exhaustive repository tree.

## Running the assessments

### Prerequisites

- Python 3.11 or newer and Boto3
- AWS CLI configured with a profile named `cloud-lab`
- An existing lab bucket and access to the required S3 read APIs
- AWS Config enabled in `us-east-1`, with the encryption rule configured
- IAM permission for `config:GetComplianceDetailsByConfigRule` scoped to the account's Config rules

The existing custom S3 script contains the designated lab bucket name. Adapt it locally if reproducing the lab in another account. AWS infrastructure and Config recording may incur usage charges.

From the repository root in PowerShell, with the Python environment active:

```powershell
python -m pip install boto3
$env:AWS_PROFILE = "cloud-lab"

# Verify the active AWS identity
aws sts get-caller-identity --profile cloud-lab

# Run the custom assessment from the Python directory
Push-Location python
python check_s3.py
Pop-Location

# Retrieve resource-level AWS Config evaluations
python python/check_config.py
```

The scripts produce separate JSON evidence files in `python/`. The Config output includes the collection timestamp, rule name, region, evaluation count, resource identifiers, compliance status and AWS-recorded evaluation timestamps. The `has_more_results` field flags a response with additional pages; full pagination is planned.

The Config collector uses the named local AWS profile. CI-compatible credential configuration for that script is planned as part of expanding automated reporting.

## Documentation and evidence

| Looking for | Read |
|---|---|
| AWS Config evaluation criteria and manual comparison | [Comparison workpaper](docs/aws-config-comparison.md) |
| Custom control assessment logic | [check_s3.py](python/check_s3.py) |
| AWS Config evidence collection | [check_config.py](python/check_config.py) |
| Development history | [Commit history](https://github.com/RojasJonathan/cloud-lab/commits/main/) |

## Roadmap

### Completed

- [x] Provision S3 infrastructure using Terraform and HCP Terraform
- [x] Test Sentinel policy-as-code in advisory mode
- [x] Implement custom S3 versioning, public access and default encryption checks
- [x] Generate JSON evidence and publish existing GitHub Actions reporting artifacts
- [x] Configure AWS Config recorder, service-linked role and evidence delivery channel
- [x] Perform a manual S3 encryption compliance comparison
- [x] Retrieve AWS Config evaluations programmatically using Python / Boto3

### Next

- [ ] Automate comparison of custom and AWS Config assessment evidence by resource and control
- [ ] Distinguish matching, mismatched, missing and stale assessments
- [ ] Expand AWS Config rule coverage and map equivalent controls
- [ ] Add dynamic resource discovery and full API pagination
- [ ] Demonstrate positive and negative compliance test cases
- [ ] Add a KMS encryption requirement

### Later

- [ ] Manage AWS Config through Terraform
- [ ] Extend Sentinel policies and enforcement testing
- [ ] Expand CI checks, including infrastructure security scanning and automated reporting
- [ ] Assess additional AWS services, including IAM, EC2 and VPC
- [ ] Map relevant controls to recognized security frameworks
- [ ] Publish a sanitized portfolio dashboard through GitHub Pages
- [ ] Explore Grafana for historical compliance monitoring and Power BI for risk reporting

## Public repository and evidence handling

This is a personal learning environment, not a production compliance service. The project uses lab resources and synthetic or purpose-built test cases.

Never commit AWS credentials, access keys, tokens or production data. Local AWS credentials and the new Config evidence file are excluded by the current Git ignore rules. Some existing lab identifiers and custom evidence are already tracked; sanitizing evidence and removing unnecessary identifiers from public reporting remain planned improvements. Any future public dashboard should consume sanitized data only.

## About

Built by [Jonathan Rojas](https://github.com/RojasJonathan), an IT Audit Manager developing hands-on skills in cloud security, GRC and compliance automation.

The project documents both technical configuration and audit reasoning: the risk addressed, assessment criteria, evidence collected, and limitations of the resulting conclusions.

Documentation layout inspired by [Clouds Against Humanity](https://github.com/ChiefGyk3D/Clouds-Against-Humanity).
