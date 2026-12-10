import duckdb


connection = duckdb.connect()


connection.execute("""
    CREATE SECRET localstack_s3 (
        TYPE S3,
        KEY_ID 'test',
        SECRET 'test',
        REGION 'us-east-1',
        ENDPOINT 'localstack:4566',
        URL_STYLE 'path',
        USE_SSL false
    )
""")


parquet_path = "s3://de-c1w2-data-lake/gold/dim_customers/*.parquet"


result = connection.execute(f"""
    SELECT *
    FROM read_parquet('{parquet_path}')
    LIMIT 10
""").fetchall()


for row in result:
    print(row)


result = connection.execute(f"""
    SELECT
        COUNT(*) AS customer_count
    FROM read_parquet('{parquet_path}')
""").fetchone()

print("Customer count:", result[0])


connection.close()