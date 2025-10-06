# generate_health_data.py
import uuid, random, os
from datetime import datetime, timedelta
from faker import Faker
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

fake = Faker()
OUT = 'output'
os.makedirs(OUT, exist_ok=True)

ICD10 = ['I10','E11','J18','N17','K35','Z00','I63','E78','M54']
PROCS = ['47002','10180','44950','47562','50590']

def write_parquet(df, name):
    path = os.path.join(OUT, name)
    table = pa.Table.from_pandas(df)
    pq.write_table(table, path, compression='SNAPPY')
    print('Wrote', path, len(df))

def gen_patients(n=500):
    rows=[]
    for _ in range(n):
        pid=str(uuid.uuid4())
        rows.append({
            'patient_id': pid,
            'birth_date': fake.date_of_birth(minimum_age=0, maximum_age=100).isoformat(),
            'gender': random.choice(['M','F','U']),
            'zipcode': fake.zipcode(),
            'race': random.choice(['White','Black','Asian','Other']),
            'ethnicity': random.choice(['Not Hispanic', 'Hispanic']),
            'deidentified_flag': 'Y'
        })
    df=pd.DataFrame(rows)
    write_parquet(df,'patients.parquet')
    return list(df['patient_id'])

def gen_encounters(patient_ids, n=2000):
    rows=[]
    for i in range(n):
        enc=f'enc-{i+1:07d}'
        pid=random.choice(patient_ids)
        admit=datetime.utcnow()-timedelta(days=random.randint(0,365))
        dis=admit+timedelta(days=random.randint(0,10), hours=random.randint(0,23))
        rows.append({
            'encounter_id':enc,
            'patient_id':pid,
            'facility_id':f'FAC-{random.randint(1,50):02d}',
            'provider_id':f'PROV-{random.randint(200,999)}',
            'admit_ts':admit.isoformat()+'Z',
            'discharge_ts':dis.isoformat()+'Z',
            'encounter_type': random.choice(['Inpatient','Outpatient','Emergency']),
            'primary_diagnosis': random.choice(ICD10),
            'total_charge': round(random.uniform(200.0,20000.0),2),
            'payer': random.choice(['Medicare','Private','SelfPay'])
        })
    df=pd.DataFrame(rows)
    write_parquet(df,'encounters.parquet')
    return list(df['encounter_id'])

def gen_procs(encounter_ids, n=1500):
    rows=[]
    for _ in range(n):
        rows.append({
            'procedure_id': str(uuid.uuid4()),
            'encounter_id': random.choice(encounter_ids),
            'procedure_code': random.choice(PROCS),
            'procedure_date': (datetime.utcnow()-timedelta(days=random.randint(0,365))).isoformat()+'Z',
            'provider_id': f'PROV-{random.randint(200,999)}',
            'cost': round(random.uniform(100.0,5000.0),2)
        })
    df=pd.DataFrame(rows)
    write_parquet(df,'procedures.parquet')

def gen_vitals(encounter_ids, n=10000):
    rows=[]
    metrics=[('heart_rate','bpm'),('spo2','%'),('bp_sys','mmHg'),('temp','C')]
    for _ in range(n):
        metric, unit = random.choice(metrics)
        rows.append({
            'event_id': str(uuid.uuid4()),
            'encounter_id': random.choice(encounter_ids),
            'patient_id': None,
            'device_id': f'DEV-{random.randint(100,500)}',
            'metric': metric,
            'value': round(random.uniform(36.0,140.0),2),
            'unit': unit,
            'ts': (datetime.utcnow()-timedelta(seconds=random.randint(0,31536000))).isoformat()+'Z'
        })
    df=pd.DataFrame(rows)
    write_parquet(df,'vitals.parquet')

def gen_schedule(n=300):
    rows=[]
    for i in range(n):
        rows.append({
            'schedule_id': f'sch-{i+1:07d}',
            'facility_id': f'FAC-{random.randint(1,50):02d}',
            'or_room_id': f'OR-{random.randint(1,20)}',
            'surgeon_id': f'SURG-{random.randint(1,200)}',
            'patient_id': str(uuid.uuid4()),
            'scheduled_start_ts': (datetime.utcnow() + timedelta(days=random.randint(-30,30))).isoformat()+'Z',
            'scheduled_end_ts': (datetime.utcnow() + timedelta(days=random.randint(-30,30), hours=2)).isoformat()+'Z',
            'status': random.choice(['Scheduled','Completed','Cancelled'])
        })
    df=pd.DataFrame(rows)
    write_parquet(df,'schedule.parquet')

def gen_claims(encounter_ids, n=1000):
    rows=[]
    for i in range(n):
        enc = random.choice(encounter_ids)
        billed = round(random.uniform(200.0,25000.0),2)
        paid = billed * random.choice([0.0, 0.7, 0.9, 1.0])
        rows.append({
            'claim_id': str(uuid.uuid4()),
            'encounter_id': enc,
            'amount_billed': billed,
            'amount_paid': round(paid,2),
            'claim_status': random.choice(['Pending','Paid','Denied']),
            'payor': random.choice(['Medicare','Private']),
            'claim_date': (datetime.utcnow() - timedelta(days=random.randint(0,90))).date().isoformat()
        })
    df=pd.DataFrame(rows)
    write_parquet(df,'claims.parquet')

def main():
    print("Generating small sample datasets in", OUT)
    pids = gen_patients(500)
    encs = gen_encounters(pids, 2000)
    gen_procs(encs, 1500)
    gen_vitals(encs, 10000)
    gen_schedule(300)
    gen_claims(encs, 1000)
    print("done")

if __name__ == '__main__':
    main()
