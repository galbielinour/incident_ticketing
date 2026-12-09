import pytest
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv

from helpers.api_service import TicketAPI
from helpers.ui_page import TicketPage

# Muat variabel .env
load_dotenv()

def test_create_ticket_and_verify_in_ui():
    """
    Skenario End-to-End:
    1. Buat tiket via API
    2. Ambil ID tiket
    3. Login ke UI
    4. Cari tiket di UI
    5. Validasi tiket muncul
    """
    with sync_playwright() as p:
        
        # --- API Create TICKET ---
        # Inisialisasi API Context dari Playwright
        api_context = p.request.new_context(timeout=30_000)
        api_service = TicketAPI(api_context)
        
        # Panggil API dan simpan ID
        ticket_id = api_service.create_ticket()
        #ticket_id = "" # Ganti dengan ID tiket yang valid jika ingin menguji UI tanpa membuat tiket baru
        
        # --- Login and Find Ticket UI ---
        # Launch browser (ubah headless=False jika ingin melihat browser berjalan)
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()
        
        ui_page = TicketPage(page)
        
        ui_page.login()
        ui_page.navigate_to_target_page()
        ui_page.search_ticket(ticket_id)
        
        assert ui_page.verify_ticket_exists(ticket_id), f"Tiket {ticket_id} tidak ditemukan di UI!"

        #ui_page.process_next_action()
        ui_page.process_ticket_until_closed()
        
        browser.close()
        api_context.dispose()