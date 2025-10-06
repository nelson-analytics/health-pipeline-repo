# glue/transform_encounters.py
from awsglue.context import GlueContext
from pyspark.context import SparkContext
from pyspark.sql.functions import col, to_timestamp, year, month, dayofmonth

sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session

input_path = 's3://your-bucket/bronze/encounters/'
output_path = 's3://your-bucket/silver/encounters/'

print('Reading from', input_path)
df = spark.read.parquet(input_path)

df2 = df.withColumn('admit_ts', to_timestamp(col('admit_ts')))

# derive partition keys
df2 = df2.withColumn('year', year(col('admit_ts'))).withColumn('month', month(col('admit_ts'))).withColumn('day', dayofmonth(col('admit_ts')))

(df2.repartition(200)
    .write
    .mode('append')
    .partitionBy('year','month','day')
    .parquet(output_path))

print('Wrote to', output_path)
