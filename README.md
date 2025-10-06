# Health Pipeline - Starter Repo

This repo provides a starter implementation of a scalable healthcare data pipeline on AWS.

## What's included
- `generate_health_data.py` - synthetic data generator (Parquet output)
- `dags/health_pipeline_dag.py` - Airflow DAG (MWAA/local) to orchestrate ingestion and transform
- `glue/transform_encounters.py` - PySpark script for Glue/EMR
- `infra/` - sample Terraform files for S3, Kinesis, IAM role, and Redshift Serverless
- `requirements.txt` - python deps for local dev
- `.github/workflows/terraform.yml` - simple CI workflow

## Quick start (local dev)
1. Create and activate a Python virtual env:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Generate small sample data locally:
   ```bash
   python generate_health_data.py
   ```
   Files will be written to `./output/`.

3. (Optional) Run Airflow locally using official Docker Compose (see Airflow docs). Place this repo under your Airflow DAGs volume.

4. To push to AWS (sandbox):
   - Create S3 bucket and update `infra/main.tf` variables.
   - Deploy Terraform to create resources or create them manually in console.
   - Upload `output/` to S3: `aws s3 cp output/ s3://<bucket>/bronze/ --recursive`
   - Configure Glue job using `glue/transform_encounters.py` and run; or run as EMR step.

## Notes
- Replace placeholders in Terraform and scripts with your AWS account values.
- For PHI data, ensure you have a BAA and comply with HIPAA.
