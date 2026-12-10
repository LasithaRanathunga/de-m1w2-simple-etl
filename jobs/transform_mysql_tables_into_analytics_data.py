from pyspark.sql import SparkSession


# -----------------------------------------------------------------------------
# Spark session
# -----------------------------------------------------------------------------

spark = (
    SparkSession.builder
    .appName("DE-C1W2-MySQL-Analytics-Transformations")
    .getOrCreate()
)


# -----------------------------------------------------------------------------
# LocalStack S3 configuration
# -----------------------------------------------------------------------------

spark.conf.set(
    "spark.hadoop.fs.s3a.endpoint",
    "http://localstack:4566",
)

spark.conf.set(
    "spark.hadoop.fs.s3a.access.key",
    "test",
)

spark.conf.set(
    "spark.hadoop.fs.s3a.secret.key",
    "test",
)

spark.conf.set(
    "spark.hadoop.fs.s3a.path.style.access",
    "true",
)

spark.conf.set(
    "spark.hadoop.fs.s3a.connection.ssl.enabled",
    "false",
)


# -----------------------------------------------------------------------------
# MySQL JDBC configuration
# -----------------------------------------------------------------------------

jdbc_url = "jdbc:mysql://mysql:3306/classicmodels"

connection_properties = {
    "user": "root",
    "password": "root",
    "driver": "com.mysql.cj.jdbc.Driver",
}


# -----------------------------------------------------------------------------
# Extract data from source tables
# -----------------------------------------------------------------------------

def read_mysql_table(table_name):
    return (
        spark.read
        .jdbc(
            url=jdbc_url,
            table=table_name,
            properties=connection_properties,
        )
    )


customers = read_mysql_table("customers")
orders = read_mysql_table("orders")
orderdetails = read_mysql_table("orderdetails")
products = read_mysql_table("products")
productlines = read_mysql_table("productlines")


# -----------------------------------------------------------------------------
# Helper for Spark SQL transformations
# -----------------------------------------------------------------------------

def spark_sql_query(query, mapping):
    for alias, dataframe in mapping.items():
        dataframe.createOrReplaceTempView(alias)

    return spark.sql(query)


# -----------------------------------------------------------------------------
# Transform data to build a star schema
# -----------------------------------------------------------------------------

sql_query_dim_customers = """
with dim_customers as (
    select
        customerNumber,
        customerName,
        contactLastName,
        contactFirstName,
        phone,
        addressLine1,
        addressLine2,
        creditLimit
    from customers
)
select * from dim_customers
"""

dim_customers = spark_sql_query(
    query=sql_query_dim_customers,
    mapping={
        "customers": customers,
    },
)


sql_query_dim_products = """
with dim_products as (
    select
        products.productCode,
        products.productName,
        products.productLine,
        products.productScale,
        products.productVendor,
        products.productDescription,
        productlines.textDescription as productLineDescription
    from products
    left join productlines using (productLine)
)
select * from dim_products
"""

dim_products = spark_sql_query(
    query=sql_query_dim_products,
    mapping={
        "products": products,
        "productlines": productlines,
    },
)


sql_query_dim_locations = """
with dim_locations as (
    select distinct
        postalCode,
        city,
        state,
        country
    from customers
)
select * from dim_locations
"""

dim_locations = spark_sql_query(
    query=sql_query_dim_locations,
    mapping={
        "customers": customers,
    },
)


dim_locations.createOrReplaceTempView("location")


sql_query_fact_orders = """
with fact_orders as (
    select
        orderLineNumber,
        orders.orderNumber,
        orders.customerNumber,
        location.postalCode,
        orderdetails.productCode,
        orders.orderDate,
        orders.requiredDate,
        orders.shippedDate,
        orders.status,
        orders.comments,
        orderdetails.quantityOrdered,
        orderdetails.priceEach,
        (orderdetails.quantityOrdered * orderdetails.priceEach) AS orderAmount,
        products.buyPrice,
        products.MSRP
    from orders
    left join orderdetails using (orderNumber)
    left join products using (productCode)
    left join customers using (customerNumber)
    left join location using (postalCode)
)
select * from fact_orders
"""

fact_orders = spark_sql_query(
    query=sql_query_fact_orders,
    mapping={
        "orders": orders,
        "orderdetails": orderdetails,
        "products": products,
        "location": dim_locations,
    },
)


# -----------------------------------------------------------------------------
# Display transformed data
# -----------------------------------------------------------------------------

print("dim_customers:")
dim_customers.show()

print("dim_products:")
dim_products.show()

print("dim_locations:")
dim_locations.show()

print("fact_orders:")
fact_orders.show()


# -----------------------------------------------------------------------------
# Write Parquet data to LocalStack S3
# -----------------------------------------------------------------------------

target_path = "s3a://de-c1w2-data-lake/gold"


dim_customers.write \
    .mode("overwrite") \
    .option("compression", "snappy") \
    .parquet(f"{target_path}/dim_customers")


dim_products.write \
    .mode("overwrite") \
    .option("compression", "snappy") \
    .parquet(f"{target_path}/dim_products")


dim_locations.write \
    .mode("overwrite") \
    .option("compression", "snappy") \
    .parquet(f"{target_path}/dim_locations")


fact_orders.write \
    .mode("overwrite") \
    .option("compression", "snappy") \
    .parquet(f"{target_path}/fact_orders")


# -----------------------------------------------------------------------------
# Finish
# -----------------------------------------------------------------------------

spark.stop()