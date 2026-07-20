from app.database.mongodb import Machine



def get_total_machine_count_by_plant(plant_id):


    count = Machine.count_documents(
        {
            "machine_plant_id": plant_id,
            "machine_status": "active"
        }
    )


    return count