from app.database.influx import query_api

from app.config import (
    INFLUX_BUCKET
)



# ======================================
# Get latest machine status
# ======================================

def get_machine_status():


    query = f'''

    from(bucket: "{INFLUX_BUCKET}")

        |> range(start: -24h)


        |> filter(fn: (r) =>
            r._measurement == "machine_status"
        )


        |> filter(fn: (r) =>
            r._field == "status"
            or
            r._field == "rfid"
        )


        |> group(columns: [
            "machine_id",
            "_field"
        ])


        |> last()

    '''


    result = query_api.query(query)



    machines = {}



    for table in result:

        for record in table.records:


            machine_id = record.values.get(
                "machine_id"
            )


            if machine_id not in machines:

                machines[machine_id] = {

                    "machine_id":
                        machine_id,

                    "device_id":
                        record.values.get(
                            "device_id"
                        ),

                    "organization_id":
                        record.values.get(
                            "organization_id"
                        ),

                    "plant_id":
                        record.values.get(
                            "plant_id"
                        ),

                    "status":
                        None,

                    "rfid":
                        None,

                    "time":
                        record.get_time().isoformat()

                }



            # status field

            if record.get_field() == "status":

                machines[machine_id]["status"] = record.get_value()



            # rfid field

            elif record.get_field() == "rfid":

                machines[machine_id]["rfid"] = record.get_value()



    return list(
        machines.values()
    )