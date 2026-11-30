import os
from uuid import uuid4
from playwright.sync_api import APIRequestContext
from .utils import required_env, get_json_path

class TicketAPI:
    def __init__(self, api_context: APIRequestContext):
        self.api_context = api_context
        self.create_url = required_env("API_CREATE_URL")
        self.created_id_path = required_env("API_CREATED_ID_PATH")
        
        # Setup Headers dinamis dari .env
        api_key_header = os.getenv("API_KEY_HEADER", "api_key")
        api_id_header = os.getenv("API_ID_HEADER", "api_id")
        
        self.headers = {
            "Content-Type": "application/json",
            api_key_header: required_env("API_KEY"),
            api_id_header: required_env("API_ID"),
        }

    def _build_payload(self) -> dict:
        """Membuat payload dinamis dengan UUID unik."""
        unique_value = uuid4().hex
        return {
            "service_id": required_env("TICKET_SERVICE_ID"),
            "classification_path": required_env("TICKET_CLASSIFICATION_PATH"),
            "channel": required_env("TICKET_CHANNEL"),
            "reported_by": required_env("TICKET_REPORTED_BY"),
            "source_ticket": required_env("TICKET_SOURCE"),
            "summary": f"{required_env('TICKET_SUMMARY_PREFIX')} {unique_value}",
            "details": f"{required_env('TICKET_DETAILS_PREFIX')} {unique_value}",
            "urgensi": required_env("TICKET_URGENSI"),
            "contact_name": os.getenv("TICKET_CONTACT_NAME", ""),
            "contact_phone": os.getenv("TICKET_CONTACT_PHONE", ""),
            "onu_rx": os.getenv("TICKET_ONU_RX", ""),
            "work_zone": required_env("TICKET_WORK_ZONE"),
            "customer_segment": required_env("TICKET_CUSTOMER_SEGMENT"),
            "service_type": required_env("TICKET_SERVICE_TYPE"),
        }

    def create_ticket(self) -> str:
        """Melakukan POST request dan mengembalikan ID tiket yang dibuat."""
        payload = self._build_payload()
        
        print(f"Calling POST API: {self.create_url}")
        response = self.api_context.post(self.create_url, headers=self.headers, data=payload)
        
        # Validasi response
        assert response.ok, f"POST returned HTTP {response.status}: {response.text()}"
        
        # Ekstrak ID menggunakan path dari .env
        response_json = response.json()
        ticket_id = get_json_path(response_json, self.created_id_path)
        
        print(f"Successfully created ticket. ID extracted: {ticket_id}")
        return ticket_id