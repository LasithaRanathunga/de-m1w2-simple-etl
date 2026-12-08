FROM quay.io/jupyter/pyspark-notebook:latest

USER root

# Install MySQL Connector/J so Spark can connect to MySQL through JDBC.
ARG MYSQL_CONNECTOR_VERSION=9.6.0

RUN curl -fL \
    "https://repo1.maven.org/maven2/com/mysql/mysql-connector-j/${MYSQL_CONNECTOR_VERSION}/mysql-connector-j-${MYSQL_CONNECTOR_VERSION}.jar" \
    -o "${SPARK_HOME}/jars/mysql-connector-j-${MYSQL_CONNECTOR_VERSION}.jar"

USER ${NB_UID}