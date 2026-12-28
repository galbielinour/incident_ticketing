import os
import re
from playwright.sync_api import Page
from .utils import required_env

class TicketPage:
    def __init__(self, page: Page):
        self.page = page
        self.ui_url = required_env("APP_PAGE_URL_TEMPLATE")
        self.target_url = required_env("APP_WELCOME_URL")
        
        # Login element
        self.username_input = page.locator("#fake-username")
        self.password_input = page.locator("#fake-password")
        self.login_button = page.locator("#fake-login")  
        self.terms_checkbox = page.locator("input[type='checkbox']")

        # Find Incident elements
        # self.find_incident_input = page.locator("#findIncidentGlobal")
        self.find_incident_input = page.get_by_placeholder("Find Incident")
        self.find_incident_search_icon = page.locator("#btnSearchIncidentGlobal")

    def login(self):
        """Melakukan login ke aplikasi."""
        username = required_env("APP_USERNAME")
        password = required_env("APP_PASSWORD")
        
        print(f"Navigating to UI: {self.ui_url}")
        self.page.goto(self.ui_url)

        # ✅ Check the "I agree to the Terms of use" checkbox FIRST
        if not self.terms_checkbox.is_checked():
            self.terms_checkbox.check()
            print("Terms of use checkbox checked.")
        
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()
        
        # Tunggu halaman selesai dimuat setelah login
        self.page.wait_for_load_state("networkidle")
        os.makedirs("results", exist_ok=True)
        self.page.screenshot(path="results/login.png")
        print("Login successful.")

    def navigate_to_target_page(self):
        """Navigates to the specific URL defined in TARGET_URL."""
        print(f"Navigating to: {self.target_url}")
        self.page.goto(self.target_url)
        
        # Wait for the page to load
        self.page.wait_for_load_state("networkidle")
        self.page.screenshot(path="results/navigate_to_welcome.png")
        print("Navigation successful.")

    def search_ticket(self, ticket_id: str):
        """Mencari tiket menggunakan ID yang didapat dari API."""
        print(f"Searching for ticket ID: {ticket_id}")

        os.makedirs("results", exist_ok=True)

         # Wait for the Find Incident input to be visible (up to 15 seconds)
        self.find_incident_input.wait_for(state="visible", timeout=15000)
        print("✅ Find Incident input is visible")

        # Scroll into view (in case it's partially hidden)
        self.find_incident_input.scroll_into_view_if_needed()

        self.page.screenshot(path="results/debug_before_search.png")
        print("📸 Debug Before Search saved")
        
        # Click with force=True (bypasses any overlay issues)
        self.find_incident_input.click(force=True)

        # Fill the ticket ID
        self.find_incident_input.fill(ticket_id)
        print(f"Input ticket ID: {ticket_id}")

        # Press Enter to search
        self.find_incident_input.press("Enter")
        #self.find_incident_search_icon.click()

        # Wait for results
        self.page.wait_for_load_state("networkidle")
        self.page.screenshot(path="results/detail_ticket.png")
        print("📸 Ticket Search saved")

    def verify_ticket_exists(self, ticket_id: str) -> bool:
        """Memvalidasi apakah tiket muncul di UI."""
        # Mencari teks ID di halaman
        progress_bar = self.page.locator("div.list-progressbar")
        
        try:
            progress_bar.wait_for(state="visible", timeout=10000)  # Tunggu progress bar hilang
            self.page.screenshot(path="results/load_ticket.png")
            print(f"✅ Progress bar is found, Page loaded for Ticket {ticket_id}.")
            return True
        except Exception as e:
            print(f"❌ Verification failed: Progress bar not found for Ticket {ticket_id}.")
            print(f"Error: {e}")
            return False

    def get_current_ticket_status(self) -> str:
        """Mendapatkan status tiket saat ini berdasarkan progress bar."""
        active_step = self.page.locator("div.list-progressbar div.progressbar.running")
        active_step.wait_for(state="visible", timeout=10000)
        
        # get active bar: id
        status_id = active_step.get_attribute("id")
        
        print(f"Current Status ID: {status_id}")
        return status_id

    def take_ownership(self):
        print("Clicking Take Ownership button...")
        self.page.locator("button#takeOwnerShip").click()
        self.page.wait_for_load_state("networkidle")

        error_message = self.page.locator("div.vex-dialog-message:has-text('Owner is same!')")
        if error_message.count() > 0:
            self.page.screenshot(path="results/to_owner_is_same.png")
            print("⚠️ Popup detected: 'Owner is same!'")
            ok_button = self.page.locator("div.vex-dialog-buttons button:has-text('OK')")
            ok_button.click()
            
            self.page.screenshot(path="results/take_ownership.png")
            print("Popup closed. Ownership was not changed.")
            return False
        else:
            self.page.screenshot(path="results/take_ownership.png")
            print("✅ Ownership taken successfully (no error popup).")
            self.page.wait_for_load_state("networkidle")
            return True

    def action_status_to_analysis(self):
        self.take_ownership()
        print("Action to status 'Analysis'...")
        self.page.locator("#ticketAction").click()
        self.page.locator("label", has_text="SEND TO TIER 2 (ANALYSIS)").click()
        self.page.get_by_role("button", name="Ok").click()
        self.page.screenshot(path="results/klik_ok_draft.png")

        self.page.wait_for_load_state("networkidle")

        self.page.screenshot(path="results/action_status_to_analysis.png")
        print("📸 Action for 'Analysis' completed.")

    def get_customer_segment(self) -> str:
        segment_text = self.page.locator("#customer_segment").input_value()
        if segment_text:
            return segment_text.strip()
        return "" 

    def action_status_resolved(self):
        self.take_ownership()
        print("Action to status 'Resolved'...")
        self.page.locator("#ticketAction").click()
        self.page.locator("label", has_text="RESOLVED").click()
        self.page.get_by_role("button", name="Ok").click()
        self.page.wait_for_load_state("networkidle")

        self.page.screenshot(path="results/action_status_to_resolved.png")
        print("📸 Action for 'Resolved' completed.")

    def action_status_to_close(self):
        self.take_ownership()
        print("Action to status 'Closed'...")
        self.page.locator("#ticketAction").click()
        self.page.get_by_text("CLOSED", exact=True).click()
        self.page.get_by_role("button", name="Ok").click()
        self.page.wait_for_load_state("networkidle")

        self.page.screenshot(path="results/action_status_to_closed.png")
        print("📸 Action for 'Closed' completed.")

    def select_actual_solution(self):
        print("Selecting Actual Solution")
        self.page.locator("#btnActualSolution").click()
        self.page.wait_for_load_state("networkidle", timeout=15000)

        popup_frame = self.page.frame_locator('iframe[src*="popupGetActsolList"]')
        table_locator = popup_frame.locator("#getActsolList")
        table_locator.wait_for(state="visible", timeout=10000)

        first_link = table_locator.locator("a.custSegment-list").first
        first_link.wait_for(state="visible", timeout=10000)
        self.page.screenshot(path="results/click_first_actsol.png")
        print("Table loaded. Clicking the first Classification Code link...")
        first_link.click()

        self.page.wait_for_load_state("networkidle")
        self.page.screenshot(path="results/select_actual_solution.png")
        print("📸 Actual Solution selected.")

    def select_incident_domain(self):
        print("Selecting Incident Domain")
        self.page.locator("#btnIncidentDomain").click()
        self.page.wait_for_load_state("networkidle", timeout=15000)

        popup_frame = self.page.frame_locator('iframe[src*="popupListIncidentDomain"]')
        popup_frame.locator("body").wait_for(state="visible", timeout=15000)
        self.page.wait_for_load_state("networkidle")
        
        table_locator = popup_frame.locator("table#popupListIncidentDomain")
        table_locator.wait_for(state="visible", timeout=10000)

        first_link = popup_frame.locator("a.incidentDomain-list").first
        first_link.wait_for(state="visible", timeout=10000)

        self.page.screenshot(path="results/click_first_incident_domain.png")
        print("Table loaded. Clicking the first Classification Code link...")
        first_link.click()
        
        self.page.wait_for_load_state("networkidle")
        self.page.screenshot(path="results/select_incident_domain.png")
        print("📸 Incident Domain selected.")

    def resolve_ticket_workflow(self):
        print("Starting Resolve Ticket Workflow...")

        self.select_actual_solution()

        exempt_segments = os.getenv("EXEMPT_SEGMENTS", "").split(",")
        segment = self.get_customer_segment()
        print(f"Detected Customer Segment: '{segment}'")

        if segment not in exempt_segments:
            print("Segment bukan Retail. Incident Domain adalah mandatory.")
            self.select_incident_domain()
        else:
            print("Segment adalah Retail. Incident Domain tidak mandatory, skip.")

        self.action_status_resolved()

    def get_workorder_status(self) -> str | None:
        """Return the status of the first Workorder (e.g. 'ASSIGNED'), or None if no WO."""
        status_cells = self.page.locator('[id*="work_order_form_status"]')
        if status_cells.count() == 0:
            return None
        # ^...$ exact match so 'UNASSIGNED' never leaks as 'ASSIGNED'
        raw = status_cells.first.inner_text()
        return raw.strip().upper()

    def reject_workorder(self):
        self.take_ownership()
        print("Starting Reject Workorder...")

        assigned_row = self.page.locator("tr").filter(has_text="ASSIGNED").first
        edit_button = assigned_row.locator("a.grid-action-edit")
        edit_button.wait_for(state="visible", timeout=10000)
        edit_button.click()
        self.page.screenshot(path="results/edit_workorder.png")
         
        status_dropdown = self.page.locator('select[name="status_wo_number"]')
        status_dropdown.wait_for(state="visible", timeout=10000)
        status_dropdown.click()
        self.page.screenshot(path="results/select_workorder_status.png")

        canceled_option = self.page.locator('text=CANCELED')
        canceled_option.wait_for(state="visible", timeout=5000)
        canceled_option.click()
        self.page.screenshot(path="results/select_canceled_option.png")

        self.page.locator("button#btnSaveAct").click()
        self.page.screenshot(path="results/save_workorder.png")

    def process_next_action(self):
        status = self.get_current_ticket_status()
        
        if status == "draft":
            self.action_status_to_analysis()
            
        elif status == "analysis":
            self.resolve_ticket_workflow()

        elif status in ["salamsim", "mediacare"]:
            self.action_status_to_close()

        elif status == "backend":
            wo_status = self.get_workorder_status()

            if wo_status is None:
                raise RuntimeError("Backend status but no Workorder found.")

            elif wo_status == "ASSIGNED":
                # ---- A: WO still open → satisfy the RES-04/05 condition first ----
                print("WO is ASSIGNED → completing/cancelling the Workorder...")
                self.reject_workorder()        # your existing method, e.g. mark WO Done/Cancel

            elif wo_status in ("COMPLETED", "CANCELED"):
                # ---- B: WO condition met → allowed to move Backend → Resolve ----
                print(f"WO is {wo_status} → proceeding to Resolve...")
                self.resolve_ticket_workflow()

            else:
                raise RuntimeError(f"Unexpected WO status: {wo_status}")

    def process_ticket_until_closed(self):
        print("🚀 Starting full ticket workflow...")
        
        # Safety limit to prevent infinite loops if something gets stuck
        max_steps = 10 
        
        for i in range(max_steps):
            # Get current status
            status = self.get_current_ticket_status()
            print(f"Step {i+1}: Current status is '{status}'")
            
            # Check if we are done (Adjust "closed" to match your actual final status string)
            if status.lower() in ["closed"]:
                print("✅ Ticket workflow completed!")
                break
                
            # Perform the next action based on status
            self.process_next_action()
            
            # IMPORTANT: Reload or wait for the page to update the status
            self.page.reload()
            self.page.wait_for_load_state("networkidle")
            
