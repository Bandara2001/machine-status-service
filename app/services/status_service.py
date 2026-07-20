from app.database.influx import (
    query_api,
    write_api
)

from app.config import (
    INFLUX_BUCKET,
    INFLUX_ORG
)

from influxdb_client import Point

from datetime import datetime, timezone

from app.services.machine_count_service import (
    get_total_machine_count_by_plant
)

# ======================================
# Cache for latest machine status
# ======================================

last_status_cache = {}


# ======================================
# Get latest machine status
# ======================================

def get_latest_status(machine_id):

    # First check cache
    if machine_id in last_status_cache:
        return last_status_cache[machine_id]

    # Cache miss -> query Influx once
    query = f'''
    from(bucket: "{INFLUX_BUCKET}")
        |> range(start: -24h)
        |> filter(fn: (r) => r._measurement == "machine_status")
        |> filter(fn: (r) => r.machine_id == "{machine_id}")
        |> filter(fn: (r) => r._field == "status")
        |> sort(columns: ["_time"], desc: true)
        |> limit(n:1)
    '''

    result = query_api.query(query)

    for table in result:
        for record in table.records:

            status = record.get_value()

            print("Latest Influx status:", status)

            # Save to cache
            last_status_cache[machine_id] = status

            return status

    return None



# ======================================
# Get machine count and offline count
# ======================================

def get_machine_count_by_plant(plant_id):


    total_machine_count = get_total_machine_count_by_plant(
        plant_id
    )


    query = f'''

    from(bucket: "{INFLUX_BUCKET}")

        |> range(start: -24h)

        |> filter(fn: (r) =>
            r._measurement == "machine_status"
        )

        |> filter(fn: (r) =>
            r.plant_id == "{plant_id}"
        )

        |> filter(fn: (r) =>
            r._field == "status"
        )

        |> group(columns:["machine_id"])

        |> last()

    '''


    result = query_api.query(query)


    offline_machine_count = 0


    for table in result:

        for record in table.records:


            if record.get_value() == "OFF":

                offline_machine_count += 1



    return {

        "total_machine_count":
            total_machine_count,


        "offline_machine_count":
            offline_machine_count

    }

# ======================================
# Write status change
# ======================================

def write_machine_status(data):


    point = (

        Point(
            "machine_status"
        )


        .tag(
            "machine_id",
            data["machine_id"]
        )


        .tag(
            "device_id",
            data["device_id"]
        )


        .tag(
            "organization_id",
            data["organization_id"]
        )


        .tag(
            "plant_id",
            data["plant_id"]
        )


        .field(
            "status",
            data["status"]
        )


        .field(
            "rfid",
            data["rfid"]
        )


        .time(
            datetime.now(
                timezone.utc
            )
        )

    )


    write_api.write(

        bucket=INFLUX_BUCKET,

        org=INFLUX_ORG,

        record=point

    )


    last_status_cache[data["machine_id"]] = data["status"]

    print("Written to InfluxDB")