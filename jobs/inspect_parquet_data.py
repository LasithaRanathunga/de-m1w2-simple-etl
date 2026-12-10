from pyspark.sql import SparkSession


spark = (
    SparkSession.builder
    .appName("DE-C1W2-Inspect-Parquet")
    .getOrCreate()
)


base_path = "s3a://de-c1w2-data-lake/gold"


datasets = [
    "dim_customers",
    "dim_products",
    "dim_locations",
    "fact_orders",
]


for dataset in datasets:
    print("\n" + "=" * 80)
    print(f"DATASET: {dataset}")
    print("=" * 80)

    path = f"{base_path}/{dataset}"

    df = spark.read.parquet(path)

    print("\nSchema:")
    df.printSchema()

    print("\nColumns:")
    print(df.columns)

    print("\nRow count:")
    print(df.count())

    print("\nFirst 5 rows:")
    df.show(5, truncate=False)


spark.stop()