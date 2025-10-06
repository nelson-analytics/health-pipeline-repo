# dags/health_pipeline_dag.py
from airflow import DAG
from airflow.providers.amazon.aws.operators.s3 import S3ListOperator
from airflow.providers.amazon.aws.operators.glue import AwsGlueJobOperator
from airflow.operators.python import PythonOperator
from datetime import datetime

def ge_check():
    # placeholder - import and run your Great Expectations checks here
    print('Running GE checks...')

with DAG('health_pipeline', start_date=datetime(2025,1,1), schedule_interval='@hourly', catchup=False) as dag:
    list_new = S3ListOperator(task_id='list_new_files', bucket='${{ params.bucket }}', prefix='bronze/', aws_conn_id='aws_default')

    run_glue = AwsGlueJobOperator(
        task_id='glue_transform_encounters',
        job_name='glue_transform_encounters',
        script_location='s3://YOUR_BUCKET/glue/scripts/transform_encounters.py',
        aws_conn_id='aws_default'
    )

    quality = PythonOperator(task_id='ge_checks', python_callable=ge_check)

    list_new >> run_glue >> quality
