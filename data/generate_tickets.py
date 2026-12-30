"""Generate a fictional dataset of IT support tickets.

All tickets, names and companies are invented, so the dataset can be shared
freely. Run:  python data/generate_tickets.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
N_TICKETS = 600
OUT = Path(__file__).parent / "tickets.csv"

# issue type -> (category, list of problem phrasings, resolution)
ISSUES = {
    "vpn_connect": ("Network", [
        "VPN does not connect from home office",
        "Cannot connect to the company VPN, error 809",
        "VPN client keeps disconnecting after a few minutes",
        "GlobalConnect VPN stuck on 'connecting'",
    ], "Reinstalled the VPN client, reset the network adapter and re-imported the VPN profile. Connection is stable again."),
    "password_reset": ("Account", [
        "Forgot my Windows password and I am locked out",
        "Account locked after too many wrong passwords",
        "Password expired, cannot log in to my laptop",
        "Need a password reset for my user account",
    ], "Verified the user's identity, unlocked the account in Active Directory and set a temporary password that must be changed at next login."),
    "printer": ("Hardware", [
        "Printer on 2nd floor prints blank pages",
        "Cannot add the network printer to my laptop",
        "Print jobs stay in the queue and never print",
        "Printer shows paper jam but there is no paper stuck",
    ], "Cleared the print queue, restarted the print spooler service and reinstalled the printer driver. Test page printed fine."),
    "email_sync": ("Email", [
        "Outlook is not receiving new emails",
        "Emails stuck in the Outbox and not sending",
        "Outlook on my phone stopped syncing",
        "Shared mailbox does not show up in Outlook",
    ], "Repaired the Outlook profile, cleared the offline cache and re-added the mailbox. Mail is syncing again."),
    "wifi": ("Network", [
        "Laptop cannot see the office Wi-Fi",
        "Wi-Fi connected but no internet access",
        "Wi-Fi very slow in meeting room B",
        "Laptop drops off Wi-Fi every hour",
    ], "Updated the wireless driver and removed the old Wi-Fi profile; reconnected with the correct certificate. Connection is stable."),
    "software_install": ("Software", [
        "Need Python and VS Code installed on my laptop",
        "Request to install Adobe Acrobat Reader",
        "Software Center install fails with error 0x87D00324",
        "Cannot install a program, admin rights required",
    ], "Approved the request and installed the software through the software deployment portal. Installation verified."),
    "slow_laptop": ("Hardware", [
        "Laptop is very slow when starting up",
        "Computer freezes when I open several programs",
        "Laptop fan is loud and everything is slow",
        "High CPU usage makes my laptop unusable",
    ], "Removed unneeded startup programs, ran disk cleanup and installed pending updates. Boot time and performance are back to normal."),
    "access_request": ("Account", [
        "Need access to the finance shared drive",
        "Please give me read rights for the project folder",
        "Cannot open the HR SharePoint site, access denied",
        "Request access to the reporting database",
    ], "Got approval from the data owner and added the user to the matching security group. Access confirmed after re-login."),
    "mfa": ("Account", [
        "New phone, my authenticator app codes no longer work",
        "Not receiving MFA push notifications",
        "Lost my phone and cannot sign in with MFA",
        "Two-factor login loops back to the sign-in page",
    ], "Reset the MFA registration and guided the user through enrolling the authenticator app on the new device."),
    "teams_audio": ("Software", [
        "Others cannot hear me in Teams calls",
        "Teams camera shows a black screen",
        "Echo and bad audio in Teams meetings",
        "Headset not detected by Microsoft Teams",
    ], "Selected the correct audio and camera devices in Teams settings, updated the headset driver and cleared the Teams cache."),
}

DEPARTMENTS = ["Finance", "HR", "Sales", "Marketing", "Engineering", "Operations", "Lab"]
PRIORITIES = ["Low", "Medium", "High"]
EXTRAS = ["", " since this morning", " after the last update", " - urgent, client meeting soon", " on my second laptop too"]


def generate(n=N_TICKETS, seed=SEED):
    rng = random.Random(seed)
    start = date(2026, 1, 5)
    rows = []
    for i in range(1, n + 1):
        issue = rng.choice(list(ISSUES))
        category, problems, resolution = ISSUES[issue]
        opened = start + timedelta(days=rng.randint(0, 330))
        hours = round(rng.lognormvariate(1.2, 0.8), 1)
        rows.append({
            "ticket_id": f"T-{i:05d}",
            "opened": opened.isoformat(),
            "department": rng.choice(DEPARTMENTS),
            "category": category,
            "issue_type": issue,
            "priority": rng.choices(PRIORITIES, weights=[5, 4, 1])[0],
            "title": rng.choice(problems) + rng.choice(EXTRAS),
            "resolution": resolution,
            "hours_to_resolve": hours,
        })
    return rows


def main():
    rows = generate()
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} tickets to {OUT}")


if __name__ == "__main__":
    main()
