from influxdb_client import InfluxDBClient
from influxdb_client.client.write_api import SYNCHRONOUS

from app.config import (
    INFLUX_URL,
    INFLUX_TOKEN,
    INFLUX_ORG
)

client = InfluxDBClient(
    url=INFLUX_URL,
    token=INFLUX_TOKEN,
    org=INFLUX_ORG
)

query_api = client.query_api()

write_api = client.write_api(
    write_options=SYNCHRONOUS
)