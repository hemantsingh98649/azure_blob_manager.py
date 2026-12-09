import os
from datetime import datetime, timedelta, timezone
from azure.storage.blob import (
    BlobServiceClient,
    BlobSasPermissions,
    generate_blob_sas,
)
from azure.core.exceptions import AzureError


def create_container_if_not_exists(blob_service_client, container_name):
    """Create an Azure Blob Storage container if it does not already exist."""
    try:
        container_client = blob_service_client.get_container_client(container_name)
        if not container_client.exists():
            container_client.create_container()
            print(f"Container '{container_name}' created successfully.")
        else:
            print(f"Container '{container_name}' already exists.")
        return container_client
    except AzureError as e:
        print(f"Error accessing or creating container: {e}")
        return None


def upload_file_to_blob(blob_service_client, container_name, local_file_path, blob_name):
    """Upload a local file to an Azure Blob container."""
    try:
        blob_client = blob_service_client.get_blob_client(
            container=container_name, blob=blob_name
        )
        with open(local_file_path, "rb") as data:
            blob_client.upload_blob(data, overwrite=True)
        print(f"Uploaded '{local_file_path}' as blob '{blob_name}'.")
        return True
    except (AzureError, OSError) as e:
        print(f"Upload failed: {e}")
        return False


def generate_sas_url(account_name, account_key, container_name, blob_name, expiry_hours=1):
    """Generate a time-limited Shared Access Signature (SAS) URL for secure read access."""
    sas_token = generate_blob_sas(
        account_name=account_name,
        container_name=container_name,
        blob_name=blob_name,
        account_key=account_key,
        permission=BlobSasPermissions(read=True),
        expiry=datetime.now(timezone.utc) + timedelta(hours=expiry_hours),
    )
    return f"https://{account_name}.blob.core.windows.net/{container_name}/{blob_name}?{sas_token}"


if __name__ == "__main__":
    CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING", "")
    ACCOUNT_NAME = os.getenv("AZURE_STORAGE_ACCOUNT_NAME", "demoaccount")
    ACCOUNT_KEY = os.getenv("AZURE_STORAGE_ACCOUNT_KEY", "your_account_key")
    CONTAINER = "app-documents"
    LOCAL_FILE = "summary.pdf"
    BLOB_NAME = "reports/summary.pdf"

    if CONNECTION_STRING:
        service_client = BlobServiceClient.from_connection_string(CONNECTION_STRING)
        if create_container_if_not_exists(service_client, CONTAINER):
            if upload_file_to_blob(service_client, CONTAINER, LOCAL_FILE, BLOB_NAME):
                sas_link = generate_sas_url(ACCOUNT_NAME, ACCOUNT_KEY, CONTAINER, BLOB_NAME)
                print(f"Temporary SAS Download URL: {sas_link}")
