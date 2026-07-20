import json
import paho.mqtt.client as mqtt
import asyncio


from app.events.status_events import (
    send_status_update
)


from app.config import (
    MQTT_BROKER,
    MQTT_PORT,
    MQTT_TOPIC
)


from app.services.machine_lookup import (
    get_machine_details
)


from app.services.status_service import (
    get_latest_status,
    write_machine_status
)


from app.services.user_validation import (
    get_user_by_rfid,
    validate_device_machine,
    check_main_operator
)


from app.mqtt_response import (
    send_response
)



# =====================================================
# PROCESS MACHINE STATUS MESSAGE
# =====================================================

def process_message(
        client,
        payload
):


    print("\n========== RAW MQTT DATA ==========")


    print(
        json.dumps(
            payload,
            indent=4
        )
    )



    machine_id = payload.get(
        "machine_id"
    )


    device_id = payload.get(
        "device_id"
    )


    rfid = payload.get(
        "changed_by"
    )



    print(
        "\nMachine ID:",
        machine_id
    )


    print(
        "Device ID:",
        device_id
    )


    print(
        "RFID:",
        rfid
    )



    # =====================================================
    # USER VALIDATION
    # =====================================================

    user = get_user_by_rfid(
        rfid
    )


    if not user:


        send_response(

            client,

            {
                "status":"failed",
                "message":
                    "Invalid or inactive user",

                "device_id":
                    device_id
            }

        )


        print(
            "User validation failed"
        )


        return




    # =====================================================
    # DEVICE + MACHINE VALIDATION
    # =====================================================


    valid, result = validate_device_machine(

        device_id,

        machine_id

    )



    if not valid:


        send_response(

            client,

            {
                "status":"failed",

                "message":
                    result,

                "device_id":
                    device_id

            }

        )


        print(
            "Device validation failed"
        )


        return




    device = result



    # =====================================================
    # MAIN OPERATOR VALIDATION
    # =====================================================


    is_main_operator = check_main_operator(

        device,

        rfid

    )



    if not is_main_operator:



        send_response(

            client,

            {
                "status":"failed",

                "message":
                    "User is not main operator",

                "device_id":
                    device_id
            }

        )


        print(
            "Main operator validation failed"
        )


        return




    print(
        "Authorization successful"
    )



    # =====================================================
    # MongoDB lookup for enrichment
    # =====================================================


    location = get_machine_details(

        machine_id,

        device_id

    )



    if not location:


        print(
            "Cannot enrich message"
        )


        send_response(

            client,

            {
                "status":"failed",

                "message":
                    "Machine details not found",

                "device_id":
                    device_id
            }

        )


        return




    # =====================================================
    # Enriched message
    # =====================================================


    enriched_data = {


        "machine_id":
            machine_id,


        "device_id":
            device_id,


        "organization_id":
            location[
                "organization_id"
            ],


        "plant_id":
            location[
                "plant_id"
            ],


        "status":
            payload.get(
                "machine_status"
            ),


        "rfid":
            rfid

    }




    # =====================================================
    # CHECK PREVIOUS STATUS
    # =====================================================


    previous_status = get_latest_status(

        machine_id

    )


    print(
        "Previous status:",
        previous_status
    )




    if previous_status == enriched_data["status"]:


        print(
            "Status unchanged. Ignoring..."
        )


        send_response(

            client,

            {
                "status":"success",

                "message":
                    "Status already same",

                "device_id":
                    device_id

            }

        )


        return




    # =====================================================
    # WRITE TO INFLUXDB
    # =====================================================


    write_machine_status(

        enriched_data

    )




    # =====================================================
    # MQTT SUCCESS RESPONSE TO HMI
    # =====================================================


    send_response(

        client,

        {

            "status":
                "success",

            "event_type":
                "machine_status",

            "device_id":
                device_id,

            "machine_id":
                machine_id,

            "message":
                "Machine status updated"

        }

    )




    # =====================================================
    # SSE UPDATE
    # =====================================================


    sse_data = {


        "machine_id":
            enriched_data["machine_id"],


        "device_id":
            enriched_data["device_id"],


        "status":
            enriched_data["status"]

    }



    asyncio.run(

        send_status_update(

            sse_data

        )

    )




    print(
        "\n========== ENRICHED DATA =========="
    )


    print(

        json.dumps(

            enriched_data,

            indent=4

        )

    )





# =====================================================
# MQTT CONNECT CALLBACK
# =====================================================


def on_connect(

        client,

        userdata,

        flags,

        rc

):


    if rc == 0:


        print(
            "MQTT Connected"
        )


        client.subscribe(

            MQTT_TOPIC

        )


        print(

            f"Subscribed: {MQTT_TOPIC}"

        )



    else:


        print(

            "MQTT Connection Failed:",

            rc

        )






# =====================================================
# MQTT MESSAGE CALLBACK
# =====================================================


def on_message(

        client,

        userdata,

        msg

):


    try:


        payload = json.loads(

            msg.payload.decode()

        )



        process_message(

            client,

            payload

        )



    except Exception as e:


        print(

            "Message Error:",

            e

        )





# =====================================================
# START MQTT
# =====================================================


def start_mqtt():



    client = mqtt.Client()



    client.on_connect = on_connect


    client.on_message = on_message



    print(

        "Connecting MQTT..."

    )



    client.connect(

        MQTT_BROKER,

        MQTT_PORT,

        60

    )



    client.loop_forever()