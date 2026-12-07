BLOODBRIDGE - BLOOD DONATION MANAGEMENT SYSTEM
BCA mini-project | Python + Tkinter + SQLite

WHAT'S NEW IN THIS VERSION
- Anyone can submit a blood request from the public home screen without donor registration or login.
- Requester receives a request ID (example: BB00001).
- Requester can track status using the request ID and the same contact number.
- Admin sees requester name, patient name, contact, urgency and request status.
- Existing databases are upgraded automatically with requester and urgency fields.
- Donor registration form is scrollable so the Submit button remains reachable.

RUN
1. Install Python 3.10 or newer.
2. Extract this ZIP file.
3. Open the BloodBridge folder in VS Code.
4. Open Terminal in that folder and run: python main.py
5. The SQLite database is created automatically at database/bloodbridge.db.

ADMIN DEMO LOGIN
Email: admin@bloodbridge.com
Password: admin123

PUBLIC BLOOD REQUEST FLOW
1. On the welcome screen choose "Request Blood (No Login Required)".
2. Enter requester and patient details, required blood group, hospital, city, units and urgency.
3. Submit the form and note the displayed Request ID.
4. Choose "Track Blood Request" on the welcome screen.
5. Enter the Request ID and the same contact number to view the current status.
6. Admin logs in and opens Blood Requests to approve, reject or mark a request completed.

DONOR FLOW
1. Register as a donor from New Donor Registration.
2. Log in with the registered email and password.
3. Search donors (only donors who consented to contact sharing appear).
4. View profile and toggle availability.

MODULES
- Admin and donor login
- Donor registration and profile
- Donor search with contact-sharing consent
- Public blood request without login
- Request tracking by request ID and contact number
- Admin request approval/rejection/completion
- Blood inventory administrative records
- Donation records and verification
- Dashboard summaries and CSV reports

IMPORTANT EDUCATIONAL-PROTOTYPE NOTE
This application is for academic demonstration. It does not determine clinical donor eligibility,
blood compatibility, testing, storage or transfusion release. Those decisions and actions must be
handled by qualified blood-bank professionals under applicable rules. A request marked Approved
is an administrative status only and does not mean blood is clinically available or suitable.
Demo admin credentials are for local demonstration only.
