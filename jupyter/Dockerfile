FROM quay.io/jupyter/pyspark-notebook:latest

USER root

# Install MySQL Connector/J so Spark can connect to MySQL through JDBC.
ARG MYSQL_CONNECTOR_VERSION=9.6.0

RUN curl -fL \
    "https://repo1.maven.org/maven2/com/mysql/mysql-connector-j/${MYSQL_CONNECTOR_VERSION}/mysql-connector-j-${MYSQL_CONNECTOR_VERSION}.jar" \
    -o "${SPARK_HOME}/jars/mysql-connector-j-${MYSQL_CONNECTOR_VERSION}.jar"

ENV PYTHONPATH="${SPARK_HOME}/python:${SPARK_HOME}/python/lib/py4j-0.10.9.9-src.zip"

USER ${NB_UID}