from app.database.mongodb import (
    User,
    Device,
    Machine
)



def get_user_by_rfid(rfid):


    user = User.find_one(
        {
            "user_rfid":rfid,
            "user_status":"active"
        }
    )


    return user



def validate_device_machine(
        device_id,
        machine_id
):


    device = Device.find_one(
        {
            "device_id":device_id,
            "device_status":"active"
        }
    )


    machine = Machine.find_one(
        {
            "machine_id":machine_id,
            "machine_status":"active"
        }
    )


    if not device:

        return False,"Invalid device"



    if not machine:

        return False,"Invalid machine"



    connected_machine = (
        device.get(
            "device_connected_mchines",
            {}
        )
    )


    if connected_machine.get(
        "machine_id"
    ) != machine_id:


        return False,"Machine not connected"



    return True,device



def check_main_operator(
        device,
        rfid
):


    operators = device.get(
        "device_operator",
        []
    )


    for operator in operators:


        if operator.get(
            "user_rfid"
        ) == rfid:


            return operator.get(
                "main_operator",
                False
            )


    return False