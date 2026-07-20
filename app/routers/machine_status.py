from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from fastapi import Depends

import json
import asyncio


from app.events.status_events import (
    add_client,
    remove_client
)


from app.services.status_query import (
    get_machine_status
)


from app.services.status_service import (
    get_machine_count_by_plant
)


from app.firebase_auth import (
    verify_token
)



router = APIRouter()



# ==========================================
# Get all machine statuses
# ==========================================

@router.get(
    "/machine-status"
)
def machine_status(
    user=Depends(verify_token)
):

    return get_machine_status()



# ==========================================
# SSE Machine status updates
# ==========================================

@router.get(
    "/machine-status/events"
)
async def machine_status_events(
    user=Depends(verify_token)
):


    queue = add_client()



    async def event_generator():


        try:


            while True:


                data = await queue.get()


                yield (
                    "data: "
                    +
                    json.dumps(data)
                    +
                    "\n\n"
                )


        except asyncio.CancelledError:


            remove_client(queue)



    return StreamingResponse(

        event_generator(),

        media_type="text/event-stream"

    )



# ==========================================
# Offline machine count
# ==========================================

@router.get(
    "/machine-status/offline-count"
)
def offline_machine_count(
    plant_id: str,
    user=Depends(verify_token)
):


    return get_machine_count_by_plant(
        plant_id
    )