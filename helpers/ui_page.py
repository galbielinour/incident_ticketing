import os
from playwright.sync_api import Page
from .utils import required_env

class TicketPage:
    def __init__(self, page: Page):
        self.page = page
        self.ui_url = required_env("APP_PAGE_URL_TEMPLATE")
        
        # ⚠️ PENTING: Ganti locator ini sesuai dengan elemen asli di web kamu!
        self.username_input = page.locator("#username")
        self.password_input = page.locator("#password")
        self.login_button = page.locator("button[type='submit']")
        self.search_box = page.locator("#search-input")
        self.search_button = page.locator("#btn-search")

    def login(self):
        """Melakukan login ke aplikasi."""
        username = required_env("UI_USERNAME")
        password = required_env("UI_PASSWORD")
        
        print(f"Navigating to UI: {self.ui_url}")
        self.page.goto(self.ui_url)
        
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()
        
        # Tunggu halaman selesai dimuat setelah login
        self.page.wait_for_load_state("networkidle")
        print("Login successful.")

    def search_ticket(self, ticket_id: str):
        """Mencari tiket menggunakan ID yang didapat dari API."""
        print(f"Searching for ticket ID: {ticket_id}")
        self.search_box.fill(ticket_id)
        self.search_button.click()
        self.page.wait_for_load_state("networkidle")

    def verify_ticket_exists(self, ticket_id: str) -> bool:
        """Memvalidasi apakah tiket muncul di UI."""
        # Mencari teks ID di halaman
        locator = self.page.locator(f"text={ticket_id}")
        is_visible = locator.is_visible()
        
        if is_visible:
            print(f"Verification passed: Ticket {ticket_id} is visible in UI.")
        else:
            print(f"Verification failed: Ticket {ticket_id} not found.")
            
        return is_visible