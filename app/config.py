import os
from dotenv import load_dotenv


load_dotenv()


MQTT_BROKER = os.getenv(
    "MQTT_BROKER"
)

MQTT_PORT = int(
    os.getenv("MQTT_PORT")
)


MQTT_TOPIC = os.getenv(
    "MQTT_TOPIC"
)

MONGO_URI = os.getenv(
    "MONGO_URI"
)


MONGO_DATABASE = os.getenv(
    "MONGO_DATABASE"
)

INFLUX_URL = os.getenv(
    "INFLUX_URL"
)

INFLUX_TOKEN = os.getenv(
    "INFLUX_TOKEN"
)

INFLUX_ORG = os.getenv(
    "INFLUX_ORG"
)


INFLUX_BUCKET = os.getenv(
    "INFLUX_BUCKET"
)

