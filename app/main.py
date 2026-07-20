from fastapi import FastAPI
import threading


from app.mqtt_client import start_mqtt

from app.routers import machine_status

from fastapi.middleware.cors import CORSMiddleware



app = FastAPI(
    title="Machine Status Service"
)

app.add_middleware(

    CORSMiddleware,

    allow_origins=[
        "*"
    ],

    allow_methods=[
        "*"
    ],

    allow_headers=[
        "*"
    ],

    allow_credentials=False

)


# Register API routes

app.include_router(
    machine_status.router
)



# Start MQTT in background

@app.on_event("startup")
def startup_event():

    mqtt_thread = threading.Thread(

        target=start_mqtt,

        daemon=True

    )

    mqtt_thread.start()