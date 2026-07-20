from app.database.mongodb import Device



def get_machine_details(
        machine_id,
        device_id
):


    print("\n========== MONGO LOOKUP ==========")


    print(
        "Searching device_id:",
        device_id
    )


    print(
        "Searching machine_id:",
        machine_id
    )


    # Find Device

    device = Device.find_one(
        {
            "device_id": device_id
        }
    )


    if not device:

        print(
            "Device not found"
        )

        return None



    print("\nDevice Found")



    connected_machine = device.get(
        "device_connected_mchines"
    )


    if not connected_machine:

        print(
            "Machine information missing"
        )

        return None



    database_machine_id = connected_machine.get(
        "machine_id"
    )


    print(
        "Database machine id:",
        database_machine_id
    )



    if database_machine_id != machine_id:

        print(
            "Machine ID mismatch"
        )

        return None



    # Get organization and plant

    organization_id = device.get(
        "organization_id"
    )


    plant_id = device.get(
        "device_plant_id"
    )



    if not organization_id or not plant_id:

        print(
            "Organization or Plant missing"
        )

        return None



    return {

        "organization_id": organization_id,

        "plant_id": plant_id

    }