import functions_framework

from fastapi.testclient import TestClient

from app.main import app


@functions_framework.http
def cloud_function_entry(request):

    # Preserve query parameters
    url = request.path

    if request.query_string:
        url += "?" + request.query_string.decode()

    with TestClient(app) as client:

        response = client.request(
            method=request.method,
            url=url,
            headers=dict(request.headers),
            content=request.get_data()
        )

        return (
            response.content,
            response.status_code,
            response.headers.items()
        )


#gcloud functions deploy machine-status-function --gen2 --runtime python312 --region us-central1 --source . --entry-point cloud_function_entry --trigger-http --allow-unauthenticated --env-vars-file env.yaml