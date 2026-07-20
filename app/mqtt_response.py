import json


RESPONSE_TOPIC = (
"org/plant/RFID/response"
)



def send_response(
        client,
        data
):


    client.publish(

        RESPONSE_TOPIC,

        json.dumps(data)

    )


    print(
        "Response sent:",
        data
    )