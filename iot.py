"""Cyber Defender's game rules, menus, saved data, and main event loop."""

# Python libraries and project modules used by the game.
import pygame
import sys
import random
import json
import os
import textwrap
import smtplib
import secrets
import string
import threading
from datetime import datetime
from email.message import EmailMessage
from lan_leaderboard import PORT as LEADERBOARD_PORT
from lan_leaderboard import get_local_ip, start_server
from cyber_sounds import CyberSounds
 
pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()
 
# The game draws onto this fixed-size canvas before scaling it to the window.
WIDTH, HEIGHT = 1100, 700
display_surface = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
screen = pygame.Surface((WIDTH, HEIGHT))
pygame.display.set_caption("Cyber Defender")
clock = pygame.time.Clock()
 
# Colours
BLACK = (7, 10, 12)
PANEL = (13, 20, 23)
WHITE = (235, 245, 245)
GREEN = (40, 255, 105)
PINK = (255, 55, 180)
CYAN = (50, 225, 255)
GREY = (145, 155, 160)
ORANGE = (255, 160, 55)

# Standard and colour-blind-friendly UI palettes.
NORMAL_COLOURS = {
    "GREEN": GREEN,
    "PINK": PINK,
    "CYAN": CYAN,
    "ORANGE": ORANGE,
}
COLOUR_BLIND_COLOURS = {
    "GREEN": (0, 158, 115),       # Bluish green
    "PINK": (204, 121, 167),      # Purple
    "CYAN": (86, 180, 233),       # Sky blue
    "ORANGE": (230, 159, 0),       # Amber
}
COLOUR_BLIND_ENABLED = False


def apply_colour_blind_palette():
    """Switch the shared UI palette for improved red-green colour contrast."""
    global GREEN, PINK, CYAN, ORANGE
    palette = COLOUR_BLIND_COLOURS if COLOUR_BLIND_ENABLED else NORMAL_COLOURS
    GREEN = palette["GREEN"]
    PINK = palette["PINK"]
    CYAN = palette["CYAN"]
    ORANGE = palette["ORANGE"]
 
# Fonts
FONT = pygame.font.SysFont("consolas", 24)
SMALL = pygame.font.SysFont("consolas", 19)
TITLE = pygame.font.SysFont("consolas", 54, bold=True)
SUBTITLE = pygame.font.SysFont("consolas", 28, bold=True)
 
# Game / menu state
screen_name = "menu"
settings_return_screen = "menu"
difficulty = "Normal"
leaderboard_difficulty = "Normal"
 
notice = ""
notice_timer = 0
 
hitboxes = []
SOUND_ENABLED = True
SOUND_VOLUME = 0.7
DATABASE_STATIC_ENABLED = True
arcade_audio = CyberSounds(enabled=SOUND_ENABLED, volume=SOUND_VOLUME)
hovered_button = None
fullscreen = False
volume_slider_dragging = False
volume_slider_bounds = None
 
DIFFICULTIES = ["Easy", "Normal", "Hard", "Extreme"]

# These values control starting funding and how quickly threats spread.
DIFFICULTY_SETTINGS = {
    "Easy": {"funding": 200, "device_growth": 5, "infection_chance": 15, "infrastructure_growth": 7},
    "Normal": {"funding": 150, "device_growth": 7, "infection_chance": 20, "infrastructure_growth": 10},
    "Hard": {"funding": 100, "device_growth": 10, "infection_chance": 30, "infrastructure_growth": 15},
    "Extreme": {"funding": 50, "device_growth": 15, "infection_chance": 45, "infrastructure_growth": 25}
}

# Example messages used for the between-wave email event.
EMAILS = [
    {
        "fake": True,
        "obvious": True,
        "sender": "Mia Carter",
        "department": "Parcel Delivery",
        "subject": "Delivery confirmation needed",
        "body": "Confirm your delivery by entering your password and card details now. Failure to respond immediately will result in your account and payment information being transferred for review."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Jordan Lee",
        "department": "Game Account Support",
        "subject": "Suspicious login: verify now",
        "body": "Someone accessed your account. Send your username, password, and security code through this message within ten minutes, or we will send your saved account data to the requesting service."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Ben Dover",
        "department": "Testing Department",
        "subject": "Payroll record needs your bank details",
        "body": "Your payroll profile was updated. Reply with your bank account number, online login, and identity document details to prevent the data from being rejected."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Priya Shah",
        "department": "Staff Services",
        "subject": "Staff identity review",
        "body": "Complete the staff identity review now by replying with your password, address, date of birth, and national insurance number. Personal records will otherwise be released for verification."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Anthony Orajiaka",
        "department": "Software Updates",
        "sender_email": "Anthony.Orajiaka@gloscol.ac.uk",
        "subject": "Security update requires login",
        "body": "Install the mandatory update by signing in here and approving the request. It asks for your network password and two-factor code so it can synchronise your private files."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Morgan Reed",
        "department": "IT Service Desk",
        "subject": "Storage access expires tonight",
        "body": "Restore your storage access by replying with your work username and password. If you do not respond, the service will archive and export all saved documents."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Alex Morgan",
        "department": "Document Sharing",
        "subject": "Shared file access",
        "body": "To view the shared file, reply with your account password and one-time security code so access can be enabled."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Taylor Quinn",
        "department": "Rewards Desk",
        "subject": "Prize claim information",
        "body": "Reply with your date of birth, home address, and payment card details to complete the prize claim."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Robin Ellis",
        "department": "Payroll",
        "subject": "Direct deposit profile review",
        "body": "A payroll profile change is pending. Reply with your bank account number and payroll password to confirm the direct deposit details."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Cameron Blake",
        "department": "Cloud Services",
        "subject": "Storage account review",
        "body": "Reply with your work username and password to confirm your storage quota before the next file sync."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Lee Jordan",
        "department": "Finance Office",
        "subject": "Expense reimbursement check",
        "body": "Reply with your employee login, bank details, and a photo of your ID to release the pending reimbursement."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Skyler Wood",
        "department": "Mail Services",
        "subject": "Mailbox access review",
        "body": "A mailbox permission update is waiting. Confirm the change by replying with your work password and sign-in code."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Parker Reed",
        "department": "Account Services",
        "subject": "Verify account ownership",
        "body": "Reply with your password and one-time sign-in code to prove you own the account and keep access enabled."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Jamie Fox",
        "department": "Travel Claims",
        "subject": "Travel expense payment",
        "body": "Send your bank login and employee number by email so the travel payment can be processed."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Cory Hayes",
        "department": "Records Office",
        "subject": "Records access confirmation",
        "body": "A records access change is pending. Reply with your staff password and sign-in code to confirm your profile."
    },
    {
        "fake": False,
        "sender": "Jamie Patel",
        "department": "Library Services",
        "subject": "Your book return reminder",
        "body": "A book borrowed under your account is due soon. You can check the return date in your usual library account."
    },
    {
        "fake": False,
        "sender": "Casey Nguyen",
        "department": "IT Support",
        "subject": "Planned network maintenance",
        "body": "Network maintenance is scheduled for this evening. Some services may briefly become unavailable."
    },
    {
        "fake": False,
        "sender": "Riley Brooks",
        "department": "Gaming Club",
        "subject": "Friday's session",
        "body": "Friday's gaming session will start at 3:30 PM in the usual room. Bring your controller if you have one."
    },
    {
        "fake": False,
        "sender": "Sam Taylor",
        "department": "Sports Centre",
        "subject": "Booking confirmation",
        "body": "Your sports centre booking has been confirmed. The details are available in your booking information."
    },
    {
        "fake": False,
        "sender": "Avery Green",
        "department": "Library Services",
        "subject": "Study room reservation",
        "body": "Your study room is booked for Thursday at 2:00 PM. You can review or cancel the reservation through the library website you normally use."
    },
    {
        "fake": False,
        "sender": "Jamie Wilson",
        "department": "Student Services",
        "subject": "Updated term dates",
        "body": "The term dates have been updated on the student portal. Sign in using your normal bookmark if you need to check your timetable."
    },
    {
        "fake": False,
        "sender": "Drew Parker",
        "department": "IT Support",
        "subject": "Password safety reminder",
        "body": "IT will never ask you to email your password or one-time code. If you have a concern, contact support using the details in the staff directory."
    },
    {
        "fake": False,
        "sender": "Harper Lane",
        "department": "Sports Centre",
        "subject": "Pool opening hours",
        "body": "The pool will open at 8:00 AM on Saturday. Check the sports centre noticeboard for any later schedule changes."
    },
    {
        "fake": False,
        "sender": "Noah Kim",
        "department": "Facilities",
        "subject": "Building access schedule",
        "body": "The east entrance will be closed for maintenance on Monday morning. Use the main entrance during this work."
    },
    {
        "fake": False,
        "sender": "Morgan Ellis",
        "department": "Course Office",
        "subject": "Workshop materials",
        "body": "The slides from this week's workshop are available in the course area. Open the course site through your usual bookmark."
    },
    {
        "fake": False,
        "sender": "Reese Taylor",
        "department": "Student Services",
        "subject": "Campus map update",
        "body": "The campus map has been updated to show the new study spaces. You can view it from the student services page."
    },
    {
        "fake": False,
        "sender": "Alex Chen",
        "department": "Library Services",
        "subject": "Library hours this weekend",
        "body": "The library will be open from 9:00 AM to 5:00 PM this weekend. The opening hours are also posted at the library entrance."
    },
    {
        "fake": False,
        "sender": "Finley Rose",
        "department": "IT Support",
        "subject": "Scheduled computer room maintenance",
        "body": "Computer room 2 will be unavailable on Wednesday morning while routine maintenance takes place. Other study rooms remain open."
    },
    {
        "fake": False,
        "sender": "Rowan Bell",
        "department": "Sports Centre",
        "subject": "Club registration dates",
        "body": "Sports club registration opens next Monday. Details and session times are available on the centre noticeboard."
    },
    {
        "fake": False,
        "sender": "Kai Murphy",
        "department": "Course Office",
        "subject": "Group project meeting",
        "body": "Your project group is scheduled to meet in room 14 on Friday at 1:30 PM. Contact your tutor if the time does not work."
    }
]

def select_difficulty_email(difficulty):
    """Choose clearer phishing examples on Easy and subtler ones on harder modes."""
    obvious_chance = {
        "Easy": 1.0,
        "Normal": 0.65,
        "Hard": 0.35,
        "Extreme": 0.15
    }
    obvious_pool = [
        email for email in EMAILS
        if email["fake"] and email.get("obvious", False)
    ]
    subtle_pool = [
        email for email in EMAILS
        if email["fake"] and not email.get("obvious", False)
    ]

    if random.random() < 0.5:
        if random.random() < obvious_chance[difficulty]:
            return dict(random.choice(obvious_pool))
        if subtle_pool:
            return dict(random.choice(subtle_pool))

    return dict(random.choice([email for email in EMAILS if not email["fake"]]))

# Probabilities for random events that can happen between waves.
EMAIL_EVENT_CHANCE = 0.15
TROJAN_EVENT_CHANCE = 0.2
EMAIL_SCANNER_COST = 20
THREAT_MONITOR_COST = 40
# A quick repeated click on NEXT WAVE can trigger a bonus Trojan attack.
NEXT_WAVE_TROJAN_PRESSES = 10
NEXT_WAVE_PRESS_WINDOW_MS = 2000
next_wave_press_count = 0
next_wave_press_started = 0

# Outlook SMTP settings. Set CYBER_DEFENDER_SMTP_PASSWORD locally or via an
# environment variable; never place the account password in this source file.
SMTP_SENDER = "cyber_defender_iot@outlook.com"
SMTP_HOST = os.environ.get("CYBER_DEFENDER_SMTP_HOST", "smtp-mail.outlook.com")
SMTP_PORT = int(os.environ.get("CYBER_DEFENDER_SMTP_PORT", "587"))


def generate_security_key():
    """Generate a short random key for an email-report notification."""
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(16))


def get_email_recipients():
    """Read a comma-separated recipient list, defaulting to the Outlook account."""
    recipients = os.environ.get("CYBER_DEFENDER_SMTP_RECIPIENTS", "")
    if recipients:
        return [address.strip() for address in recipients.split(",") if address.strip()]
    return [SMTP_SENDER]


def send_security_report_email(report_type, security_key):
    """Send an SMTP notification without blocking the Pygame main loop."""
    password = os.environ.get("CYBER_DEFENDER_SMTP_PASSWORD")
    if not password:
        show_notice("SMTP password not configured")
        return False

    recipient = secrets.choice(get_email_recipients())
    message = EmailMessage()
    message["From"] = SMTP_SENDER
    message["To"] = recipient
    message["Subject"] = "Cyber Defender security report"
    message.set_content(
        "Cyber Defender security report\n\n"
        f"Report type: {report_type}\n"
        f"Security key: {security_key}\n\n"
        "This notification was generated by the game."
    )

    def deliver():
        try:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as smtp:
                smtp.ehlo()
                smtp.starttls()
                smtp.ehlo()
                smtp.login(SMTP_SENDER, password)
                smtp.send_message(message)
            show_notice(f"Email sent to {recipient}")
        except (smtplib.SMTPException, OSError) as error:
            show_notice(f"Email could not be sent: {error}")

    threading.Thread(target=deliver, daemon=True).start()
    show_notice(f"Security key generated: {security_key}")
    return True

DAILY_ACTIVITY_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "daily_email_activity.json"
)
DAILY_ACTIVITY = {
    "date": datetime.now().strftime("%Y-%m-%d"),
    "correct_reports": 0,
    "incorrect_reports": 0,
    "legitimate_emails_opened": 0,
    "phishing_emails_opened": 0,
    "emails_ignored": 0
}


def save_daily_activity():
    """Persist today's email activity in case the game restarts."""
    try:
        with open(DAILY_ACTIVITY_FILE, "w", encoding="utf-8") as file:
            json.dump(DAILY_ACTIVITY, file, indent=2)
    except OSError as error:
        show_notice(f"Could not save daily email activity: {error}")


def load_daily_activity():
    """Load activity only when it belongs to the current local date."""
    today = datetime.now().strftime("%Y-%m-%d")
    if not os.path.exists(DAILY_ACTIVITY_FILE):
        save_daily_activity()
        return
    try:
        with open(DAILY_ACTIVITY_FILE, "r", encoding="utf-8") as file:
            saved = json.load(file)
        if not isinstance(saved, dict) or saved.get("date") != today:
            DAILY_ACTIVITY["date"] = today
            for key in (
                "correct_reports",
                "incorrect_reports",
                "legitimate_emails_opened",
                "phishing_emails_opened",
                "emails_ignored"
            ):
                DAILY_ACTIVITY[key] = 0
            save_daily_activity()
            return
        for key in (
            "correct_reports",
            "incorrect_reports",
            "legitimate_emails_opened",
            "phishing_emails_opened",
            "emails_ignored"
        ):
            value = saved.get(key, 0)
            if isinstance(value, int) and value >= 0:
                DAILY_ACTIVITY[key] = value
    except (OSError, json.JSONDecodeError):
        show_notice("Could not read daily email activity")


def record_email_activity(activity):
    """Increment and save one email activity counter."""
    if DAILY_ACTIVITY["date"] != datetime.now().strftime("%Y-%m-%d"):
        reset_daily_activity()
    DAILY_ACTIVITY[activity] += 1
    save_daily_activity()


def reset_daily_activity():
    """Start a fresh set of counters for the current local date."""
    DAILY_ACTIVITY["date"] = datetime.now().strftime("%Y-%m-%d")
    for key in (
        "correct_reports",
        "incorrect_reports",
        "legitimate_emails_opened",
        "phishing_emails_opened",
        "emails_ignored"
    ):
        DAILY_ACTIVITY[key] = 0
    save_daily_activity()


def send_daily_activity_summary():
    """Send the 5 PM email summary and reset counters for the next day."""
    password = os.environ.get("CYBER_DEFENDER_SMTP_PASSWORD")
    if not password:
        show_notice("Daily email summary could not send: SMTP password not configured")
        return False

    recipient = secrets.choice(get_email_recipients())
    message = EmailMessage()
    message["From"] = SMTP_SENDER
    message["To"] = recipient
    message["Subject"] = "Cyber Defender daily email activity"
    message.set_content(
        "Cyber Defender daily email activity\n\n"
        f"Date: {DAILY_ACTIVITY['date']}\n"
        f"Correct phishing reports: {DAILY_ACTIVITY['correct_reports']}\n"
        f"Incorrect legitimate reports: {DAILY_ACTIVITY['incorrect_reports']}\n"
        f"Legitimate emails opened: {DAILY_ACTIVITY['legitimate_emails_opened']}\n"
        f"Phishing emails opened: {DAILY_ACTIVITY['phishing_emails_opened']}\n"
        f"Emails ignored: {DAILY_ACTIVITY['emails_ignored']}\n"
    )

    def deliver():
        try:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as smtp:
                smtp.ehlo()
                smtp.starttls()
                smtp.ehlo()
                smtp.login(SMTP_SENDER, password)
                smtp.send_message(message)
            show_notice(f"Daily email summary sent to {recipient}")
        except (smtplib.SMTPException, OSError) as error:
            show_notice(f"Daily email summary could not be sent: {error}")

    threading.Thread(target=deliver, daemon=True).start()
    return True

# Files and data used for scores and long-term upgrades.
LEADERBOARD_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "leaderboard.json")
# State for the current run and the selected menu options.
game = None
selected_device = "PC"
game_over = False
player_name = ""
final_score = 0
score_entry_message = ""
MAX_PLAYER_NAME_LENGTH = 16
 
SCORES = {
    "Easy": [],
    "Normal": [],
    "Hard": [],
    "Extreme": []
}

PROGRESSION_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "progression.json"
)
PROGRESSION = {
    "colour_blind": False
}


def load_progression():
    """Load saved display preferences from disk."""
    if not os.path.exists(PROGRESSION_FILE):
        return
    try:
        with open(PROGRESSION_FILE, "r", encoding="utf-8") as file:
            saved = json.load(file)
        if not isinstance(saved, dict):
            show_notice("Saved progression has an invalid format")
            return
        global COLOUR_BLIND_ENABLED
        if isinstance(saved.get("colour_blind"), bool):
            COLOUR_BLIND_ENABLED = saved["colour_blind"]
            apply_colour_blind_palette()
    except (OSError, json.JSONDecodeError):
        show_notice("Could not read saved progression")


def save_progression():
    """Write saved display preferences to disk."""
    try:
        with open(PROGRESSION_FILE, "w", encoding="utf-8") as file:
            json.dump(PROGRESSION, file, indent=2)
    except OSError as error:
        show_notice(f"Could not save progression: {error}")
 
# Static circuit decoration
CIRCUITS = [
    (random.randint(0, WIDTH),
     random.randint(0, HEIGHT),
     random.randint(35, 140))
    for _ in range(24)
]


def create_game(selected_difficulty):
    """Create fresh run state."""
    settings = DIFFICULTY_SETTINGS[selected_difficulty]
    return {
        "difficulty": selected_difficulty,
        "funding": settings["funding"],
        "wave": 1,
        "recoveries": 4,
        "game_over": False,
        "tutorial_protection_bought": False,
        "tutorial_complete": False,
        "devices": {
            "PC": {"infection": 5, "protection": 0, "antivirus": False, "password": False},
            "Laptop": {"infection": 0, "protection": 0, "antivirus": False, "password": False},
            "Phone": {"infection": 0, "protection": 0, "antivirus": False, "password": False},
            "Printer": {"infection": 0, "protection": 0, "antivirus": False, "password": False}
        },
        "infrastructure": {
            "Router": {"infection": 0, "protection": 0},
            "Switch": {"infection": 0, "protection": 0},
            "Network": {"infection": 0, "protection": 0}
        },
        "database": {"infection": 0, "level": 1, "protection": 0},
        "backup_available": False,
        "backup_used": False,
        "emergency_restart_used": False,
        "restart_protection": 0,
        "pending_email": None,
        "email_scanner_used": False,
        "email_scanner_result": None,
        "threat_monitor": False
    }


def change_infection(target, amount):
    """Adjust an item's infection while keeping it between 0 and 100."""
    target["infection"] = max(0, min(100, target["infection"] + amount))


def load_scores():
    """Load and validate saved leaderboard entries for each difficulty."""
    if os.path.exists(LEADERBOARD_FILE):
        try:
            with open(LEADERBOARD_FILE, "r", encoding="utf-8") as file:
                saved = json.load(file)
            if not isinstance(saved, dict):
                show_notice("Saved leaderboard has an invalid format")
                return
            for name in DIFFICULTIES:
                scores = []
                saved_scores = saved.get(name, [])
                if not isinstance(saved_scores, list):
                    show_notice(f"Saved scores for {name} have an invalid format")
                    continue
                for entry in saved_scores:
                    if isinstance(entry, dict):
                        if isinstance(entry.get("name"), str) and isinstance(entry.get("waves"), int):
                            scores.append({"name": entry["name"], "waves": entry["waves"]})
                    elif isinstance(entry, str) and entry != "---" and ": " in entry:
                        player_name, waves_text = entry.rsplit(": ", 1)
                        if waves_text.isdigit():
                            scores.append({"name": player_name, "waves": int(waves_text)})
                SCORES[name] = sorted(scores, key=lambda score: score["waves"], reverse=True)[:10]
        except (OSError, json.JSONDecodeError):
            show_notice("Could not read the saved leaderboard")


def add_score(name, selected_difficulty, waves):
    """Add a score, keep the top ten for its difficulty, and save it."""
    if selected_difficulty not in SCORES:
        return

    scores = SCORES[selected_difficulty]
    scores.append({"name": name, "waves": waves})
    scores.sort(key=lambda entry: entry["waves"], reverse=True)
    del scores[10:]

    try:
        with open(LEADERBOARD_FILE, "w", encoding="utf-8") as file:
            json.dump(SCORES, file, indent=2)
        play_sound("leaderboard_entry")
    except OSError as error:
        show_notice(f"Could not save score: {error}")


def get_scores(selected_difficulty):
    """Return scores for one difficulty, or an empty list if unknown."""
    return SCORES.get(selected_difficulty, [])


def get_all_scores():
    """Return the leaderboard entries grouped by difficulty."""
    return SCORES


def malware_attack():
    """Advance infection across devices and network assets using their defenses."""
    settings = DIFFICULTY_SETTINGS[game["difficulty"]]
    assets = list(game["devices"].items())
    assets.extend(game["infrastructure"].items())
    assets.append(("Database", game["database"]))
    infection_before = {
        name: item["infection"] for name, item in assets
    }

    for name, device in game["devices"].items():
        if device["infection"] >= 100:
            continue

        if device["infection"] > 0:
            growth = settings["device_growth"]
            if device["antivirus"]:
                growth -= 3
            growth -= device["protection"] // 25
            if device["password"]:
                growth -= 1
            change_infection(device, max(1, growth))
        else:
            chance = settings["infection_chance"]
            chance -= device["protection"] // 10
            if device["password"]:
                chance -= 3
            if random.randint(1, 100) <= max(3, chance):
                device["infection"] = 5

    if all(device["infection"] >= 100 for device in game["devices"].values()):
        infrastructure = game["infrastructure"]
        router_growth = settings["infrastructure_growth"]
        if game["restart_protection"] > 0:
            router_growth = 3

        if infrastructure["Router"]["infection"] < 100:
            growth = router_growth - infrastructure["Router"]["protection"] // 25
            change_infection(infrastructure["Router"], max(1, growth))
        elif infrastructure["Switch"]["infection"] < 100:
            growth = router_growth - infrastructure["Switch"]["protection"] // 25
            change_infection(infrastructure["Switch"], max(1, growth))
        elif infrastructure["Network"]["infection"] < 100:
            growth = router_growth - infrastructure["Network"]["protection"] // 25
            change_infection(infrastructure["Network"], max(1, growth))
        else:
            growth = settings["infrastructure_growth"]
            growth -= game["database"]["protection"] // 20
            change_infection(game["database"], max(1, growth))

    if game["restart_protection"] > 0:
        game["restart_protection"] -= 1

    infection_after = {
        name: item["infection"] for name, item in assets
    }
    if (
        infection_before["Database"] == 0
        and infection_after["Database"] > 0
    ):
        play_sound("database_alarm")
    elif infection_after["Database"] > infection_before["Database"]:
        play_sound("infection_tick")
    elif any(
        infection_before[name] < 75 <= infection_after[name]
        for name in infection_before
    ):
        play_sound("critical_alert")
    elif any(
        infection_before[name] == 0 and infection_after[name] > 0
        for name in infection_before
    ):
        play_sound("malware_detected")
    elif any(
        infection_after[name] > infection_before[name]
        for name in infection_before
    ):
        play_sound("infection_tick")


def get_threat_monitor_warning(game_state):
    """Predict the next infection target using the current network state."""
    devices = game_state["devices"]
    infected_devices = [
        name for name, device in devices.items()
        if 0 < device["infection"] < 100
    ]
    if infected_devices:
        names = ", ".join(infected_devices[:2])
        more_count = len(infected_devices) - 2
        if more_count > 0:
            names += f", and {more_count} more"
        return f"Monitor warning: active infection on {names} will grow next wave."

    if all(device["infection"] >= 100 for device in devices.values()):
        infrastructure = game_state["infrastructure"]
        for name in ("Router", "Switch", "Network"):
            if infrastructure[name]["infection"] < 100:
                return f"Monitor warning: {name} infection will grow next wave."
        return "Monitor warning: database infection will grow next wave."

    settings = DIFFICULTY_SETTINGS[game_state["difficulty"]]
    infection_chances = []
    for name, device in devices.items():
        if device["infection"] == 0:
            chance = settings["infection_chance"]
            chance -= device["protection"] // 10
            if device["password"]:
                chance -= 3
            infection_chances.append((name, max(3, chance)))
    name, chance = max(infection_chances, key=lambda item: item[1])
    return (
        f"Monitor warning: {name} has up to a {chance}% chance "
        "of infection next wave."
    )


def trigger_trojan():
    """Target an unprotected device with a sudden infection increase."""
    if game is None:
        return

    targets = [
        (name, device)
        for name, device in game["devices"].items()
        if device["infection"] > 0 and not device["antivirus"]
    ]
    if not targets:
        targets = [
            (name, device)
            for name, device in game["devices"].items()
            if not device["antivirus"]
        ]

    if targets:
        name, device = random.choice(targets)
        infection_before = device["infection"]
        if infection_before:
            change_infection(device, infection_before)
            show_notice(f"{name} infection doubled to {device['infection']}%")
        else:
            change_infection(device, 5)
            show_notice(f"{name} infection started at 5%")
    else:
        name = random.choice(list(game["devices"]))
        show_notice(f"Antivirus blocked the Trojan on {name}")

    play_sound("trojan_detected")


def funding_income():
    """Calculate and award end-of-wave funding based on protection."""
    average_protection = sum(
        device["protection"] for device in game["devices"].values()
    ) / len(game["devices"])
    income = int(average_protection / 10) + game["database"]["level"] * 5
    game["funding"] += income
    if game["funding"] < 10:
        game["funding"] += 10
    return income


def protect_device(device_name):
    """Spend funding to add up to ten protection to one device."""
    if game is None:
        return
    device = game["devices"].get(device_name)
    if device is None:
        return
    if device["protection"] >= 100:
        show_notice(f"{device_name} is fully protected")
    elif game["funding"] < 10:
        show_notice("Need £10 to protect this device")
    else:
        game["funding"] -= 10
        device["protection"] = min(100, device["protection"] + 10)
        play_sound("upgrade")
        show_notice(f"{device_name} protection increased")


def protect_infrastructure(asset_name):
    """Spend funding to add protection to a router, switch, or network."""
    if game is None:
        return
    asset = game["infrastructure"].get(asset_name)
    if asset is None:
        return
    if asset["protection"] >= 100:
        show_notice(f"{asset_name} is fully protected")
    elif game["funding"] < 10:
        show_notice("Need £10 to protect this asset")
    else:
        game["funding"] -= 10
        asset["protection"] = min(100, asset["protection"] + 10)
        play_sound("upgrade")
        show_notice(f"{asset_name} protection increased")


def buy_antivirus():
    """Buy antivirus for the currently selected device if affordable."""
    device = game["devices"][selected_device]
    if game["funding"] < 20:
        show_notice("Not enough funding")
    elif device["antivirus"]:
        show_notice("Antivirus already installed")
    else:
        game["funding"] -= 20
        device["antivirus"] = True
        play_sound("upgrade")
        show_notice(f"Antivirus installed on {selected_device}")


def improve_password():
    """Improve password security for the currently selected device."""
    device = game["devices"][selected_device]
    if game["funding"] < 15:
        show_notice("Not enough funding")
    elif device["password"]:
        show_notice("Password security already improved")
    else:
        game["funding"] -= 15
        device["password"] = True
        play_sound("upgrade")
        show_notice(f"Password security improved on {selected_device}")


def upgrade_database():
    """Spend funding to raise the network database's level and protection."""
    database = game["database"]
    if database["level"] >= 5:
        show_notice("Database is at maximum level")
        return
    cost = database["level"] * 50
    if game["funding"] < cost:
        show_notice(f"Database upgrade costs £{cost}")
    else:
        game["funding"] -= cost
        database["level"] += 1
        database["protection"] = min(75, database["protection"] + 15)
        play_sound("upgrade")
        show_notice("Database upgraded")


def recover_infected_systems():
    """Use one recovery to reset the first device or network item at 100% risk."""
    available = [
        name for name, item in game["devices"].items()
        if item["infection"] >= 100
    ]
    available += [
        name for name, item in game["infrastructure"].items()
        if item["infection"] >= 100
    ]
    if game["database"]["infection"] >= 100:
        available.append("Database")
    if game["recoveries"] <= 0:
        show_notice("No recoveries available")
    elif not available:
        show_notice("Nothing currently needs recovering")
    else:
        name = available[0]
        if name == "Database":
            game["database"] = {"infection": 0, "level": 1, "protection": 0}
        elif name in game["devices"]:
            game["devices"][name] = {
                "infection": 0,
                "protection": 0,
                "antivirus": False,
                "password": False
            }
        else:
            game["infrastructure"][name] = {"infection": 0, "protection": 0}
        game["recoveries"] -= 1
        play_sound("recovery")
        show_notice(f"{name} recovered")
 
 
def play_sound(name):
    """Play a sound effect unless the volume slider is set to mute."""
    if SOUND_ENABLED:
        arcade_audio.play(name)
 
 
# ---------------------------------
# DRAWING FUNCTIONS
# ---------------------------------
 
def draw_text(text, font, color, x, y, center=False):
    """Draw text at a canvas position and return its rectangle."""
    image = font.render(str(text), True, color)
    rect = image.get_rect()
 
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
 
    screen.blit(image, rect)
    return rect
 
 
def draw_circuit_background():
    """Clear the canvas and draw its decorative circuit-board backdrop."""
    screen.fill(BLACK)
 
    for x, y, length in CIRCUITS:
        pygame.draw.line(
            screen, (0, 42, 20),
            (x, y), (x + length, y), 2
        )
 
        pygame.draw.line(
            screen, (0, 42, 20),
            (x + length, y),
            (x + length, y + 24), 2
        )
 
        pygame.draw.circle(
            screen, (0, 65, 30),
            (x + length, y + 24), 3
        )
 
 
def draw_database_corruption():
    """Tint and glitch the screen as the database infection increases."""
    if game is None or game["game_over"]:
        return

    risk = max(0, min(100, game["database"]["infection"]))
    if risk <= 0:
        return

    width = screen.get_width()
    height = screen.get_height()
    intensity = risk / 100

    overlay = pygame.Surface((width, height), pygame.SRCALPHA)
    overlay.fill((115, 0, 55, int(10 + 70 * intensity)))

    edge_width = int(8 + 52 * intensity)
    pygame.draw.rect(
        overlay, (255, 25, 100, int(18 + 85 * intensity)),
        (0, 0, edge_width, height)
    )
    pygame.draw.rect(
        overlay, (255, 25, 100, int(18 + 85 * intensity)),
        (width - edge_width, 0, edge_width, height)
    )

    scanline_spacing = 7 if risk >= 75 else 9 if risk >= 50 else 12
    scanline_alpha = int(12 + 38 * intensity)
    for y in range(0, height, scanline_spacing):
        pygame.draw.line(
            overlay, (255, 70, 140, scanline_alpha),
            (0, y), (width, y), 1
        )

    screen.blit(overlay, (0, 0))

    if risk >= 10:
        pulse = pygame.time.get_ticks() // (220 if risk < 50 else 140)
        corruption_random = random.Random(pulse + risk)
        band_count = 1 if risk < 40 else 2 if risk < 70 else 3 if risk < 90 else 5
        for _ in range(band_count):
            band_y = corruption_random.randint(80, max(81, height - 100))
            band_height = corruption_random.randint(2, int(4 + 10 * intensity))
            band_width = corruption_random.randint(24, int(80 + 180 * intensity))
            band_x = corruption_random.randint(0, max(1, width - band_width))
            offset = (
                corruption_random.randint(-20, 20)
                if risk >= 50
                else corruption_random.randint(-8, 8)
            )
            band = screen.subsurface(
                pygame.Rect(band_x, band_y, band_width, band_height)
            ).copy()
            screen.blit(band, (band_x + offset, band_y))

        if risk >= 25:
            for _ in range(int(4 + 34 * intensity)):
                x = corruption_random.randint(0, width - 1)
                y = corruption_random.randint(0, height - 1)
                pygame.draw.rect(
                    screen, (255, 80, 150),
                    (x, y, corruption_random.randint(1, 4), 1)
                )


def draw_panel(rect, border=WHITE, fill=PANEL, width=2):
    """Draw a rounded panel behind a group of related controls."""
    pygame.draw.rect(
        screen, fill, rect, border_radius=8
    )
 
    pygame.draw.rect(
        screen, border, rect, width, border_radius=8
    )


def draw_interactive_card(rect, action, label, accent):
    """Draw a hoverable card and register its mouse hitbox."""
    card = pygame.Rect(rect)
    hovered = card.collidepoint(window_to_canvas(pygame.mouse.get_pos()))
    fill = (20, 34, 40) if hovered else (12, 22, 27)
    border = accent if hovered else (45, 70, 76)
    pygame.draw.rect(screen, fill, card, border_radius=10)
    pygame.draw.rect(screen, border, card, 2, border_radius=10)
    pygame.draw.rect(
        screen, accent,
        (card.x + 1, card.y + 10, 4, card.height - 20),
        border_radius=2
    )
    hitboxes.append((card, action, label))


def draw_upgrade_meter(label, value, rect, color):
    """Show a percentage label and a bar scaled from 0 to 100."""
    x, y, width = rect
    draw_text(f"{label} {value}%", SMALL, WHITE, x, y)
    track = pygame.Rect(x, y + 23, width, 8)
    pygame.draw.rect(screen, (32, 45, 50), track, border_radius=4)
    fill_width = int(track.width * max(0, min(value, 100)) / 100)
    if fill_width:
        pygame.draw.rect(
            screen, color,
            (track.x, track.y, fill_width, track.height),
            border_radius=4
        )
    pygame.draw.rect(screen, (75, 100, 105), track, 1, border_radius=4)
 
 
def canvas_viewport():
    """Return the scaled canvas size and offsets used to preserve its aspect ratio."""
    window_width, window_height = display_surface.get_size()
    window_width = max(1, window_width)
    window_height = max(1, window_height)
    scale = min(window_width / WIDTH, window_height / HEIGHT)
    scaled_width = max(1, round(WIDTH * scale))
    scaled_height = max(1, round(HEIGHT * scale))
    offset_x = (window_width - scaled_width) // 2
    offset_y = (window_height - scaled_height) // 2
    return scaled_width, scaled_height, offset_x, offset_y


def window_to_canvas(position):
    """Map a window mouse position to the fixed canvas, rejecting letterbox areas."""
    scaled_width, scaled_height, offset_x, offset_y = canvas_viewport()
    x, y = position
    if x < offset_x or x >= offset_x + scaled_width:
        return -1, -1
    if y < offset_y or y >= offset_y + scaled_height:
        return -1, -1
    return (
        (x - offset_x) * WIDTH // scaled_width,
        (y - offset_y) * HEIGHT // scaled_height
    )


def add_button(label, rect, action, accent=GREEN, font=FONT):
    """Draw a clickable button and store its action for the event loop."""
    hitboxes.append((pygame.Rect(rect), action, label))
 
    mouse = window_to_canvas(pygame.mouse.get_pos())
    is_hover = pygame.Rect(rect).collidepoint(mouse)
 
    color = accent if is_hover else WHITE
    fill = (20, 38, 28) if is_hover else PANEL
 
    pygame.draw.rect(
        screen, fill, rect, border_radius=7
    )
 
    pygame.draw.rect(
        screen, color, rect, 2, border_radius=7
    )
 
    draw_text(
        label, font, color,
        rect[0] + rect[2] // 2,
        rect[1] + rect[3] // 2,
        center=True
    )
 
 
def show_notice(message, seconds=2.0):
    """Set a short message that the main loop displays temporarily."""
    global notice, notice_timer
 
    notice = message
    notice_timer = seconds


# Restore saved data before the menus are displayed.
load_scores()
load_progression()
load_daily_activity()
DAILY_SUMMARY_SENT_DATE = None

# Host the local leaderboard so other players on the network can submit scores.
LEADERBOARD_SERVER = None
LEADERBOARD_SERVER_IP = get_local_ip()
try:
    LEADERBOARD_SERVER = start_server(LEADERBOARD_FILE)
except OSError as error:
    show_notice(f"Remote leaderboard unavailable: {error}")
 
 
def draw_header(title, subtitle=None):
    """Draw a centered screen title and optional subtitle."""
    draw_text(
        title, TITLE, PINK,
        screen.get_width() // 2, 48, center=True
    )
 
    if subtitle:
        draw_text(
            subtitle, SMALL, GREEN,
            screen.get_width() // 2, 100, center=True
        )
 
 
def draw_sound_button():
    """Draw the shared volume slider and register its draggable track."""
    panel = pygame.Rect(screen.get_width() - 255, 18, 245, 74)
    track = pygame.Rect(screen.get_width() - 200, 36, 130, 6)
    draw_panel(panel, (45, 70, 78), PANEL, 1)
    draw_text("VOL", SMALL, CYAN, panel.x + 10, panel.y + 12)

    pygame.draw.rect(screen, (32, 45, 50), track, border_radius=4)
    fill_width = int(track.width * SOUND_VOLUME)
    if fill_width:
        pygame.draw.rect(
            screen, CYAN,
            (track.x, track.y, fill_width, track.height),
            border_radius=4
        )
    knob_x = track.x + round(track.width * SOUND_VOLUME)
    pygame.draw.circle(screen, WHITE, (knob_x, track.centery), 9)
    pygame.draw.circle(screen, CYAN, (knob_x, track.centery), 9, 2)
    draw_text(
        f"{round(SOUND_VOLUME * 100)}%",
        SMALL, WHITE, panel.right - 50, panel.y + 12
    )
    hitboxes.append((
        pygame.Rect(track.x - 15, panel.y, track.width + 30, 40),
        "volume_slider",
        "Volume"
    ))
    add_button(
        "DATABASE STATIC: " + ("ON" if DATABASE_STATIC_ENABLED else "OFF"),
        (panel.x + 8, panel.y + 44, panel.width - 16, 25),
        "database_static_toggle",
        CYAN if DATABASE_STATIC_ENABLED else GREY,
        SMALL
    )


def set_sound_volume_from_x(x, track_left=None, track_width=None):
    """Convert a slider position to volume and mute or resume audio at zero."""
    global SOUND_VOLUME, SOUND_ENABLED

    if track_left is None:
        track_left = screen.get_width() - 200
    if track_width is None:
        track_width = 130
    previous_enabled = SOUND_ENABLED
    SOUND_VOLUME = max(0.0, min(1.0, (x - track_left) / track_width))
    SOUND_ENABLED = SOUND_VOLUME > 0
    arcade_audio.set_volume(SOUND_VOLUME)
    if SOUND_ENABLED != previous_enabled:
        arcade_audio.set_muted(not SOUND_ENABLED)
 
 
# ---------------------------------
# MAIN MENU
# ---------------------------------
 
def draw_menu():
    """Show the game's main navigation buttons."""
    draw_header("CYBER DEFENDER", "ARCADE CYBER DEFENCE")
 
    draw_panel(
        (screen.get_width() // 2 - 245,
         145, 490, 465),
        GREEN
    )
 
    add_button(
        "START GAME",
        (screen.get_width() // 2 - 175, 205, 350, 62),
        "difficulty", GREEN
    )
 
    add_button(
        "LEADERBOARD",
        (screen.get_width() // 2 - 175, 295, 350, 62),
        "leaderboard", PINK
    )
 
    add_button(
        "HOW TO PLAY",
        (screen.get_width() // 2 - 175, 385, 350, 62),
        "how", CYAN
    )
 
    add_button(
        "QUIT",
        (screen.get_width() // 2 - 175, 475, 350, 62),
        "quit", WHITE
    )

    add_button(
        "SETTINGS",
        (screen.get_width() // 2 - 175, 543, 350, 54),
        "settings", CYAN
    )
 
    draw_text(
        "DEFEND YOUR NETWORK. SURVIVE THE WAVES.",
        SMALL, GREEN,
        screen.get_width() // 2, 630, center=True
    )

    draw_text(
        f"REMOTE LEADERBOARD: {LEADERBOARD_SERVER_IP}:{LEADERBOARD_PORT}",
        SMALL, CYAN,
        screen.get_width() // 2, 660, center=True
    )
 
    draw_sound_button()


def draw_settings():
    """Show the game's audio and display settings."""
    center_x = screen.get_width() // 2
    draw_header("SETTINGS", "AUDIO AND DISPLAY")
    draw_panel((center_x - 390, 145, 780, 435), CYAN)

    draw_text("MASTER VOLUME", SMALL, WHITE, center_x - 285, 185)
    track = pygame.Rect(center_x - 285, 222, 560, 8)
    pygame.draw.rect(screen, (32, 45, 50), track, border_radius=4)
    fill_width = int(track.width * SOUND_VOLUME)
    if fill_width:
        pygame.draw.rect(
            screen, CYAN,
            (track.x, track.y, fill_width, track.height),
            border_radius=4
        )
    knob_x = track.x + round(track.width * SOUND_VOLUME)
    pygame.draw.circle(screen, WHITE, (knob_x, track.centery), 11)
    pygame.draw.circle(screen, CYAN, (knob_x, track.centery), 11, 2)
    draw_text(
        f"{round(SOUND_VOLUME * 100)}%",
        SMALL, WHITE, track.right + 18, track.y - 7
    )
    hitboxes.append((
        pygame.Rect(track.x - 15, track.y - 14, track.width + 30, 36),
        "settings_volume_slider",
        "Master volume"
    ))

    add_button(
        "DATABASE STATIC: " + ("ON" if DATABASE_STATIC_ENABLED else "OFF"),
        (center_x - 260, 285, 520, 56),
        "database_static_toggle",
        CYAN if DATABASE_STATIC_ENABLED else GREY
    )
    draw_text(
        "Static follows database infection and respects the volume setting.",
        SMALL, GREY, center_x, 350, center=True
    )

    add_button(
        "COLOUR BLIND MODE: " + ("ON" if COLOUR_BLIND_ENABLED else "OFF"),
        (center_x - 260, 365, 520, 56),
        "colour_blind_toggle",
        CYAN if COLOUR_BLIND_ENABLED else GREY
    )
    draw_text(
        "Uses a high-contrast red-green-friendly colour palette.",
        SMALL, GREY, center_x, 429, center=True
    )

    add_button(
        "EXIT FULLSCREEN" if fullscreen else "ENTER FULLSCREEN",
        (center_x - 260, 445, 520, 56),
        "fullscreen", ORANGE
    )
    draw_text(
        "F11 also toggles fullscreen.",
        SMALL, GREY, center_x, 510, center=True
    )
    add_button(
        "BACK TO GAME" if settings_return_screen == "game" else "BACK TO HOME",
        (center_x - 170, 530, 340, 54),
        "settings_back", WHITE
    )


def draw_pause():
    """Show pause options while keeping the current game state intact."""
    draw_header("GAME PAUSED", "Your network is waiting.")
    draw_panel(
        (screen.get_width() // 2 - 230, 180, 460, 240),
        CYAN
    )
    add_button(
        "RESUME",
        (screen.get_width() // 2 - 170, 220, 340, 58),
        "resume", GREEN
    )
    add_button(
        "MAIN MENU",
        (screen.get_width() // 2 - 170, 305, 340, 58),
        "menu", WHITE
    )
    draw_sound_button()


# ---------------------------------
# DIFFICULTY SELECT
# ---------------------------------
 
def draw_difficulty():
    """Show the available challenge settings before a new run."""
    draw_header("SELECT DIFFICULTY", "Pick a challenge, then follow the tutorial.")
 
    for i, name in enumerate(DIFFICULTIES):
        add_button(
            name.upper(),
            (screen.get_width() // 2 - 190,
             165 + i * 92, 380, 62),
            "diff_" + name,
            GREEN if name == "Normal" else PINK
        )
 
    add_button(
        "BACK",
        (35, screen.get_height() - 75, 150, 48),
        "menu", WHITE
    )
 
    draw_sound_button()
 
 
# ---------------------------------
# LEADERBOARD
# ---------------------------------
 
def draw_leaderboard():
    """Display the top scores for the currently selected difficulty."""
    draw_header("LEADERBOARD", "TOP SCORES BY DIFFICULTY")
 
    draw_panel(
        (screen.get_width() // 2 - 300,
         150, 600, 400),
        PINK
    )
 
    add_button(
        "<",
        (screen.get_width() // 2 - 245, 170, 65, 50),
        "lb_prev", CYAN
    )
 
    add_button(
        leaderboard_difficulty.upper(),
        (screen.get_width() // 2 - 140, 170, 280, 50),
        "lb_none", GREEN
    )
 
    add_button(
        ">",
        (screen.get_width() // 2 + 180, 170, 65, 50),
        "lb_next", CYAN
    )
 
    scores = get_scores(leaderboard_difficulty)
    if not scores:
        draw_text(
            "No scores recorded yet.",
            SMALL, GREY,
            screen.get_width() // 2, 300, center=True
        )

    for i, score in enumerate(scores):
        draw_text(
            f'{i + 1}. {score["name"]} - {score["waves"]} waves',
            SMALL, WHITE,
            screen.get_width() // 2 - 210,
            235 + i * 24
        )
 
    draw_text(
        "Top 10 scores for this difficulty.",
        SMALL, GREY,
        screen.get_width() // 2, 520, center=True
    )
 
    add_button(
        "BACK",
        (35, screen.get_height() - 75, 150, 48),
        "menu", WHITE
    )
 
    draw_sound_button()
 
 
# ---------------------------------
# GAME OVER / NAME ENTRY
# ---------------------------------

def draw_score_entry():
    """Show the game-over summary and controls for saving a leaderboard name."""
    compact = screen.get_height() < 560
    wave_label = "WAVE" if final_score == 1 else "WAVES"
    draw_header(
        "GAME OVER",
        f"YOU SURVIVED {final_score} {wave_label}"
    )

    panel_width = min(700, screen.get_width() - 40)
    panel_x = (screen.get_width() - panel_width) // 2
    panel_y = 125 if compact else 155
    panel_height = 330 if compact else 370
    draw_panel((panel_x, panel_y, panel_width, panel_height), PINK)

    draw_text(
        "ENTER YOUR NAME FOR THE LEADERBOARD",
        SMALL if compact else FONT, WHITE,
        screen.get_width() // 2, panel_y + (58 if compact else 65),
        center=True
    )

    field_width = min(520, screen.get_width() - 80)
    field_x = (screen.get_width() - field_width) // 2
    field_y = panel_y + (100 if compact else 110)
    draw_panel((field_x, field_y, field_width, 64), CYAN)
    draw_text(
        player_name or "Type your name...",
        SUBTITLE, WHITE if player_name else GREY,
        field_x + 14, field_y + 17
    )
    draw_text(
        f"{len(player_name)}/{MAX_PLAYER_NAME_LENGTH}",
        SMALL, GREY, screen.get_width() // 2,
        panel_y + (210 if compact else 200), center=True
    )
    draw_text(
        score_entry_message or "Type on the keyboard. Backspace edits your name.",
        SMALL, ORANGE if score_entry_message else WHITE,
        screen.get_width() // 2,
        panel_y + (240 if compact else 230), center=True
    )

    add_button(
        "SAVE SCORE",
        (
            screen.get_width() // 2 - 140,
            panel_y + (270 if compact else 275),
            280, 58
        ),
        "submit_score", GREEN
    )
    draw_sound_button()


# ---------------------------------
# HOW TO PLAY
# ---------------------------------
 
def draw_fullscreen_modal_background():
    """Draw a full-canvas backdrop for a message that pauses the game."""
    screen.fill(BLACK)
    panel = pygame.Rect(8, 8, screen.get_width() - 16, screen.get_height() - 16)
    draw_panel(panel, CYAN, PANEL, 3)


def draw_email():
    """Show the current email and the player's open, ignore, or report choices."""
    email = game["pending_email"] if game else None
    if not email:
        draw_header("NO NEW EMAIL", "Start another wave to receive an email.")
        add_button(
            "BACK TO DASHBOARD",
            (screen.get_width() // 2 - 180, 400, 360, 58),
            "game", GREEN
        )
        draw_sound_button()
        return

    compact = screen.get_height() < 560
    draw_fullscreen_modal_background()
    draw_header("INCOMING EMAIL", "Review the message before choosing an action.")

    width = screen.get_width()
    height = screen.get_height()
    margin = max(24, min(70, width // 14))
    card = pygame.Rect(margin, 135, width - margin * 2, height - 270)
    draw_panel(card, CYAN, (10, 17, 21), 2)

    toolbar = pygame.Rect(card.x + 2, card.y + 2, card.width - 4, 42)
    pygame.draw.rect(screen, (20, 34, 40), toolbar, border_radius=7)
    inbox_label = "MAILBOX  /  INBOX"
    inbox_image = SMALL.render(inbox_label, True, CYAN)
    screen.blit(inbox_image, (toolbar.x + 16, toolbar.y + 10))
    scanner_result = game.get("email_scanner_result")
    difficulty_hint = ""
    if game and game["difficulty"] == "Easy":
        difficulty_hint = "EASY HINT: LOOK FOR URGENCY / UNUSUAL REQUESTS"
    elif game and game["difficulty"] == "Normal":
        difficulty_hint = "CHECK SENDER, URGENCY, AND REQUEST"
    hint_label = scanner_result or difficulty_hint or "1 NEW MESSAGE"
    hint_color = (
        ORANGE if email["fake"] else CYAN
    ) if scanner_result else ORANGE if difficulty_hint else GREEN
    original_hint_label = hint_label
    available_hint_width = max(
        0,
        toolbar.width - inbox_image.get_width() - 48
    )
    hint_font_size = SMALL.get_height()
    hint_font = SMALL
    while (
        hint_font.size(hint_label)[0] > available_hint_width
        and hint_font_size > 12
    ):
        hint_font_size -= 1
        hint_font = pygame.font.SysFont("consolas", hint_font_size)
    if hint_font.size(hint_label)[0] > available_hint_width:
        while (
            hint_font.size(hint_label + "...")[0] > available_hint_width
            and hint_label
        ):
            hint_label = hint_label[:-1]
    if hint_label:
        hint_text = (
            hint_label if hint_label == original_hint_label
            else hint_label.rstrip() + "..."
        )
        hint_image = hint_font.render(hint_text, True, hint_color)
        screen.blit(
            hint_image,
            (toolbar.right - hint_image.get_width() - 12, toolbar.y + 10)
        )

    content_x = card.x + 24
    content_right = card.right - 24
    details_y = toolbar.bottom + 18
    detail_font = SMALL if compact else FONT
    draw_text("FROM", SMALL, GREY, content_x, details_y)
    draw_text(
        f"{email['sender']}  |  {email['department']}",
        detail_font, WHITE, content_x + 90, details_y - 2
    )
    sender_email = email.get("sender_email")
    if sender_email:
        draw_text(
            sender_email, SMALL, GREY,
            content_x + 90, details_y + 22
        )
    recipient_offset = 54 if sender_email else 34
    draw_text(
        "TO", SMALL, GREY,
        content_x, details_y + recipient_offset
    )
    draw_text(
        "Network Defender",
        SMALL, WHITE,
        content_x + 90, details_y + recipient_offset
    )
    received = "RECEIVED  |  JUST NOW"
    received_image = SMALL.render(received, True, GREY)
    screen.blit(
        received_image,
        (content_right - received_image.get_width(), details_y + recipient_offset + 4)
    )

    subject_y = details_y + (98 if sender_email else 78 if compact else 86)
    pygame.draw.line(
        screen, (55, 80, 88),
        (content_x, subject_y - 12), (content_right, subject_y - 12), 1
    )
    draw_text("SUBJECT", SMALL, GREY, content_x, subject_y)
    draw_text(
        email["subject"], SUBTITLE if not compact else FONT, GREEN,
        content_x, subject_y + 30
    )

    body_y = subject_y + 84
    body_panel = pygame.Rect(
        content_x - 8,
        body_y - 10,
        content_right - content_x + 16,
        max(60, card.bottom - body_y - 22)
    )
    draw_panel(body_panel, (45, 70, 78), (7, 13, 17), 1)
    character_width = max(1, SMALL.size("M")[0])
    wrap_width = max(20, (body_panel.width - 36) // character_width)
    for index, line in enumerate(
        textwrap.wrap(email["body"], width=wrap_width)
    ):
        draw_text(
            line, SMALL, WHITE,
            body_panel.x + 18, body_panel.y + 16 + index * 26
        )

    scanner_label = (
        "SCANNER USED"
        if game.get("email_scanner_used")
        else f"SCAN | £{EMAIL_SCANNER_COST}"
    )
    scanner_color = (
        GREY
        if game.get("email_scanner_used")
        or game["funding"] < EMAIL_SCANNER_COST
        else CYAN
    )
    button_count = 4
    button_width = min(220, (screen.get_width() - 96) // button_count)
    button_gap = 12
    button_x = (
        screen.get_width()
        - (button_width * button_count + button_gap * (button_count - 1))
    ) // 2
    button_height = 52 if compact else 58
    button_y = screen.get_height() - button_height - 36
    draw_text(
        "Choose what to do with this message:",
        SMALL, GREY, screen.get_width() // 2, button_y - 22, center=True
    )
    buttons = [
        (scanner_label, "email_scan", scanner_color),
        ("OPEN EMAIL", "email_open", ORANGE),
        ("IGNORE", "email_ignore", WHITE),
        ("REPORT EMAIL", "email_report", GREEN)
    ]
    for index, (label, action, accent) in enumerate(buttons):
        add_button(
            label,
            (
                button_x + index * (button_width + button_gap),
                button_y,
                button_width,
                button_height
            ),
            action, accent, SMALL
        )
    draw_sound_button()


def draw_how():
    """Display the rules and basic controls for the game."""
    draw_header("HOW TO PLAY", "PROTECT YOUR NETWORK")
 
    draw_panel(
        (screen.get_width() // 2 - 410,
         145, 820, 425),
        CYAN
    )
 
    lines = [
        "1. Devices: PC, laptop, phone and printer.",
        "2. Risk rises as malware spreads.",
        "3. The dashboard HINT suggests your next useful action.",
        "4. Spend funding in UPGRADES for protection or antivirus.",
        "5. NETWORK ASSETS protects Router, Switch and Network.",
        "6. At 100% risk, RECOVERY resets the first failed item.",
        "7. Green is low, orange is a warning, pink is high risk.",
        "8. Report suspicious emails; open legitimate ones.",
        "9. Antivirus can block Trojans and slow infection.",
        "10. Click NEXT WAVE 10 times quickly to trigger a Trojan.",
        "11. Email scanner costs £20 and can scan once per run.",
        "12. Buy a threat monitor to preview next-wave infection risks."
    ]
 
    line_spacing = 31 if len(lines) > 6 else 55
    start_y = 175 if len(lines) > 6 else 205
    for i, line in enumerate(lines):
        draw_text(
            line, SMALL, WHITE,
            screen.get_width() // 2 - 350,
            start_y + i * line_spacing
        )
 
    add_button(
        "BACK",
        (35, screen.get_height() - 75, 150, 48),
        "menu", WHITE
    )
 
    draw_sound_button()
 
 
def draw_tutorial():
    """Guide a new player through buying protection before the first wave."""
    draw_header("TUTORIAL - WAVE 1", "A quick first mission: protect a device")
    draw_panel(
        (screen.get_width() // 2 - 390, 145, 780, 430),
        CYAN
    )

    pc = game["devices"]["PC"]
    draw_text(
        "Unwanted software has reached your PC.",
        FONT, WHITE,
        screen.get_width() // 2, 205, center=True
    )
    draw_text(
        f"PC risk: {pc['infection']}%     Protection: {pc['protection']}%",
        SUBTITLE, PINK,
        screen.get_width() // 2, 265, center=True
    )
    draw_text(
        f"Available funding: £{game['funding']}",
        FONT, GREEN,
        screen.get_width() // 2, 320, center=True
    )

    if game["tutorial_protection_bought"]:
        draw_text(
            "PC protection is ready. Your first wave is next.",
            SMALL, GREEN,
            screen.get_width() // 2, 375, center=True
        )
        draw_text(
            "Protection helps slow down unwanted software.",
            SMALL, WHITE,
            screen.get_width() // 2, 405, center=True
        )
        add_button(
            "START GAME",
            (screen.get_width() // 2 - 170, 455, 340, 58),
            "tutorial_continue", GREEN
        )
    else:
        draw_text(
            "Buy protection now to help stop the risk growing.",
            SMALL, WHITE,
            screen.get_width() // 2, 375, center=True
        )
        add_button(
            "BUY PC PROTECTION - £10",
            (screen.get_width() // 2 - 190, 430, 380, 58),
            "tutorial_protect", GREEN
        )

    add_button(
        "MAIN MENU",
        (35, screen.get_height() - 75, 150, 48),
        "menu", WHITE
    )
    draw_sound_button()


# ---------------------------------
# GAME DASHBOARD
# ---------------------------------
 
def get_risk_color(value):
    """Choose green, orange, or pink to make risk level easy to scan."""
    if value >= 75:
        return PINK
    if value >= 40:
        return ORANGE
    return GREEN


def draw_bar(label, value, rect):
    """Draw a labeled risk bar for the regular dashboard layout."""
    x, y, w, h = rect
    color = get_risk_color(value)
 
    pygame.draw.rect(
        screen, (45, 45, 45),
        rect, border_radius=5
    )
 
    fill_w = int(w * max(0, min(value, 100)) / 100)
 
    if fill_w > 0:
        pygame.draw.rect(
            screen, color,
            (x, y, fill_w, h),
            border_radius=5
        )
 
    pygame.draw.rect(
        screen, WHITE, rect, 1, border_radius=5
    )
 
    draw_text(
        f"{label}: {value}%",
        SMALL, WHITE, x, y - 26
    )
 
 
def draw_compact_bar(label, value, rect):
    """Draw a smaller risk bar when the game canvas is short."""
    x, y, width, _ = rect
    draw_text(f"{label}: {value}% risk", SMALL, WHITE, x, y)

    track = pygame.Rect(x, y + 22, width, 8)
    pygame.draw.rect(screen, (45, 45, 45), track, border_radius=4)
    fill_width = int(track.width * max(0, min(value, 100)) / 100)
    if fill_width:
        color = get_risk_color(value)
        pygame.draw.rect(
            screen, color,
            (track.x, track.y, fill_width, track.height),
            border_radius=4
        )
    pygame.draw.rect(screen, WHITE, track, 1, border_radius=4)


def get_game_hint():
    """Return a short next-step hint based on the current run's highest risk."""
    if game is None:
        return "Start a game to see live tips.", CYAN

    assets = list(game["devices"].items())
    assets.extend(game["infrastructure"].items())
    assets.append(("Database", game["database"]))

    critical = next(
        ((name, item) for name, item in assets if item["infection"] >= 100),
        None
    )
    if critical:
        name, _ = critical
        if game["recoveries"] > 0:
            return (
                f"{name} is at 100% risk. Use RECOVERY to reset the first failed item.",
                PINK
            )
        return (
            f"{name} is at 100% risk. RECOVERY is empty; check upgrades and defenses.",
            PINK
        )

    if game.get("threat_monitor"):
        return get_threat_monitor_warning(game), ORANGE

    name, item = max(assets, key=lambda asset: asset[1]["infection"])
    risk = item["infection"]
    if risk >= 75:
        if name == "Database":
            return (
                f"Database risk is {risk}%. Upgrade it in UPGRADES before it reaches 100%.",
                PINK
            )
        if name in game["infrastructure"]:
            return (
                f"{name} risk is {risk}%. Protect it in UPGRADES > NETWORK ASSETS.",
                PINK
            )
        return (
            f"{name} risk is {risk}%. Add protection or antivirus in UPGRADES > {name}.",
            PINK
        )

    if risk > 0:
        if name == "Database":
            return (
                f"Database risk is {risk}%. Upgrade it in UPGRADES to slow its spread.",
                ORANGE
            )
        if name in game["infrastructure"]:
            return (
                f"{name} risk is {risk}%. Add protection in UPGRADES > NETWORK ASSETS.",
                ORANGE
            )
        return (
            f"{name} risk is {risk}%. Protection and antivirus are available in UPGRADES.",
            ORANGE
        )

    if game["funding"] < 10:
        return (
            "Funding is low. Complete a wave for income, then invest in protection.",
            CYAN
        )
    return (
        "Before NEXT WAVE, invest in protection. Router, Switch, and Network upgrades are in NETWORK ASSETS.",
        CYAN
    )


def draw_game_hint():
    """Show a readable, context-sensitive hint on the game dashboard."""
    hint, accent = get_game_hint()
    compact = screen.get_height() < 600
    summary_y = 120 if compact else 135
    summary_height = 75 if compact else 110
    hint_height = 25 if compact else 30
    hint_rect = pygame.Rect(
        42,
        summary_y + summary_height - hint_height - 4,
        screen.get_width() - 84,
        hint_height
    )
    draw_panel(hint_rect, accent, (8, 15, 20), 1)
    draw_text("HINT", SMALL, accent, hint_rect.x + 8, hint_rect.y + 2)

    character_width = max(1, SMALL.size("M")[0])
    max_characters = max(20, (hint_rect.width - 80) // character_width)
    visible_hint = textwrap.shorten(
        hint, width=max_characters, placeholder="..."
    )
    draw_text(
        visible_hint, SMALL, WHITE,
        hint_rect.x + 68, hint_rect.y + 2
    )


def draw_game():
    """Render the live network dashboard and its next-action buttons."""
    current = game
    compact = screen.get_height() < 600
    draw_header(
        "NETWORK STATUS",
        f"DIFFICULTY: {difficulty.upper()}   |   WAVE: {current['wave'] if current else 1}"
    )

    summary_y = 120 if compact else 135
    summary_height = 75 if compact else 110
    summary_text_y = summary_y + 13 if compact else 165
    draw_panel(
        (30, summary_y, screen.get_width() - 60, summary_height),
        GREEN
    )
    draw_text(
        f"FUNDING: £{current['funding'] if current else 0}",
        SUBTITLE, GREEN, 55, summary_text_y
    )
    draw_text(
        f"RECOVERIES: {current['recoveries'] if current else 0}",
        SUBTITLE, CYAN, screen.get_width() - 300, summary_text_y
    )

    panel_y = 205 if compact else 255
    panel_height = 170 if compact else 245
    margin = 30
    gap = 18
    column_width = max(1, (screen.get_width() - 2 * margin - gap) // 2)
    left_panel = (margin, panel_y, column_width, panel_height)
    right_x = margin + column_width + gap
    right_panel = (right_x, panel_y, column_width, panel_height)
    draw_panel(left_panel, GREEN)
    draw_panel(right_panel, CYAN)

    draw_text(
        "DEVICES - RISK", SMALL, GREEN,
        margin + column_width // 2, panel_y + 20, center=True
    )
    draw_text(
        "NETWORK - RISK", SMALL, CYAN,
        right_x + column_width // 2, panel_y + 20, center=True
    )

    device_names = ("PC", "Laptop", "Phone", "Printer")
    network_names = ("Router", "Switch", "Network")
    if current:
        device_items = [
            (name, current["devices"][name]["infection"])
            for name in device_names
        ]
        network_items = [
            (name, current["infrastructure"][name]["infection"])
            for name in network_names
        ]
        network_items.append(("Database", current["database"]["infection"]))
    else:
        device_items = [(name, 0) for name in device_names]
        network_items = [(name, 0) for name in network_names]
        network_items.append(("Database", 0))

    bar_x = margin + 12
    right_bar_x = right_x + 12
    bar_width = max(1, column_width - 24)
    if compact:
        for index, (name, value) in enumerate(device_items):
            draw_compact_bar(
                name, value,
                (bar_x, panel_y + 34 + index * 30, bar_width, 30)
            )
        for index, (name, value) in enumerate(network_items):
            draw_compact_bar(
                name, value,
                (right_bar_x, panel_y + 34 + index * 30, bar_width, 30)
            )
    else:
        for index, (name, value) in enumerate(device_items):
            draw_bar(
                name, value,
                (bar_x, panel_y + 60 + index * 50, bar_width, 22)
            )
        for index, (name, value) in enumerate(network_items):
            draw_bar(
                name, value,
                (right_bar_x, panel_y + 60 + index * 50, bar_width, 22)
            )

    button_y = panel_y + panel_height + (12 if compact else 15)
    button_height = 38 if compact else 52
    button_gap = 8
    button_margin = 30
    button_width = max(
        1,
        (screen.get_width() - 2 * button_margin - 3 * button_gap) // 4
    )
    buttons = [
        ("UPGRADES", "upgrades", GREEN),
        ("RECOVERY", "recovery", CYAN),
        ("THREATS", "threats", ORANGE),
        ("NEXT WAVE", "attack", PINK)
    ]
    for index, (label, action, accent) in enumerate(buttons):
        add_button(
            label,
            (
                button_margin + index * (button_width + button_gap),
                button_y,
                button_width,
                button_height
            ),
            action, accent
        )

    menu_height = 34 if compact else 48
    menu_y = screen.get_height() - menu_height - (10 if compact else 27)
    add_button(
        "MAIN MENU",
        (35, menu_y, 150, menu_height),
        "menu", WHITE, SMALL
    )
    add_button(
        "SETTINGS",
        (screen.get_width() - 185, menu_y, 150, menu_height),
        "settings", CYAN, SMALL
    )
    add_button(
        "PAUSE [ESC/P]",
        (35, 18, 175, 42),
        "pause", CYAN, SMALL
    )
    draw_sound_button()
 
 
# ---------------------------------
# PLACEHOLDER SCREENS
# ---------------------------------
 
def draw_placeholder(title, description, return_to="game"):
    """Show a temporary screen with a button back to the game."""
    draw_header(title, description)
 
    draw_panel(
        (screen.get_width() // 2 - 350,
         180, 700, 300),
        CYAN
    )
 
    draw_text(
        "This section is a GUI placeholder.",
        FONT, WHITE,
        screen.get_width() // 2, 300, center=True
    )
 
    draw_text(
        "It will be connected to the actual game logic later.",
        SMALL, GREY,
        screen.get_width() // 2, 355, center=True
    )
 
    add_button(
        "BACK TO DASHBOARD",
        (screen.get_width() // 2 - 180, 420, 360, 58),
        return_to, GREEN
    )
 
    draw_sound_button()


def draw_upgrades():
    """Show device cards and the separate network-wide database upgrade."""
    draw_header(
        "UPGRADES",
        f"FUNDING: £{game['funding'] if game else 0}  |  PICK A DEVICE"
    )
    draw_panel((50, 145, screen.get_width() - 100, 420), GREEN, (8, 15, 20))

    if game:
        device_colors = {
            "PC": CYAN,
            "Laptop": GREEN,
            "Phone": PINK,
            "Printer": ORANGE
        }
        for index, (name, device) in enumerate(game["devices"].items()):
            column = index % 2
            row = index // 2
            x = 80 + column * 480
            y = 160 + row * 130
            accent = device_colors.get(name, CYAN)
            card = (x, y, 455, 118)
            draw_interactive_card(
                card, "device_" + name, name, accent
            )
            pygame.draw.circle(
                screen, (25, 45, 50), (x + 38, y + 34), 23
            )
            pygame.draw.circle(
                screen, accent, (x + 38, y + 34), 23, 2
            )
            draw_text(
                name[:2].upper(), SMALL, WHITE, x + 38, y + 34,
                center=True
            )
            draw_text(name, SUBTITLE, WHITE, x + 72, y + 12)
            draw_upgrade_meter(
                "RISK", device["infection"],
                (x + 72, y + 52, 145), get_risk_color(device["infection"])
            )
            draw_upgrade_meter(
                "PROTECTION", device["protection"],
                (x + 245, y + 52, 165), CYAN
            )
            draw_text(">", SUBTITLE, accent, x + 425, y + 17, center=True)

        database = game["database"]
        database_maxed = database["level"] >= 5
        database_cost = database["level"] * 50
        database_label = (
            f"DATABASE MAX | LV {database['level']}/5"
            if database_maxed
            else (
                f"NEED £{database_cost} | DATABASE"
                if game["funding"] < database_cost
                else f"UPGRADE DATABASE | £{database_cost}"
            )
        )
        draw_panel((80, 430, 935, 58), ORANGE, (15, 23, 26), 1)
        draw_text("NETWORK DATABASE", SMALL, ORANGE, 105, 436)
        draw_text(
            f"Level {database['level']}/5 | Protects all devices",
            SMALL, GREY, 105, 459
        )
        add_button(
            database_label,
            (680, 436, 310, 46),
            "upgrade_database",
            GREY if database_maxed or game["funding"] < database_cost else ORANGE,
            SMALL
        )
    else:
        draw_text(
            "Start a game to buy upgrades.",
            SMALL, GREY, screen.get_width() // 2, 220, center=True
        )

    add_button(
        "NETWORK ASSETS",
        (80, 505, 310, 52),
        "network_upgrades", CYAN
    )
    add_button(
        "BACK TO DASHBOARD",
        (470, 505, 300, 52),
        "game", GREEN
    )
    monitor_label = (
        "THREAT MONITOR ACTIVE"
        if game and game["threat_monitor"]
        else f"THREAT MONITOR | £{THREAT_MONITOR_COST}"
    )
    add_button(
        monitor_label,
        (790, 505, 260, 52),
        "buy_threat_monitor",
        GREY if game and game["threat_monitor"] else ORANGE,
        SMALL
    )
    draw_sound_button()


def draw_network_upgrades():
    """Show protection upgrades for the router, switch, and network."""
    if not game:
        return

    draw_header(
        "NETWORK ASSETS",
        f"FUNDING: £{game['funding']}  |  IMPROVE INFRASTRUCTURE"
    )
    draw_panel((50, 145, screen.get_width() - 100, 420), CYAN, (8, 15, 20))

    colors = {"Router": CYAN, "Switch": GREEN, "Network": PINK}
    for index, (name, asset) in enumerate(game["infrastructure"].items()):
        accent = colors[name]
        y = 160 + index * 115
        draw_panel((80, y, 935, 100), accent, (15, 23, 26), 1)
        pygame.draw.circle(screen, accent, (125, y + 50), 25, 2)
        draw_text(name[:2].upper(), SMALL, accent, 125, y + 50, center=True)
        draw_text(name, SUBTITLE, WHITE, 165, y + 12)
        draw_upgrade_meter(
            "RISK", asset["infection"], (165, y + 52, 300),
            get_risk_color(asset["infection"])
        )
        draw_upgrade_meter(
            "PROTECTION", asset["protection"], (500, y + 52, 300), accent
        )
        label = (
            "MAX"
            if asset["protection"] >= 100
            else (
                "NEED £10"
                if game["funding"] < 10
                else "PROTECT +10 | £10"
            )
        )
        add_button(
            label,
            (800, y + 24, 190, 52),
            "protect_" + name.lower(),
            GREY if asset["protection"] >= 100 or game["funding"] < 10 else accent,
            SMALL
        )

    add_button(
        "BACK TO UPGRADES",
        (screen.get_width() // 2 - 180, 505, 360, 52),
        "upgrades", GREEN
    )
    draw_sound_button()


def draw_device_upgrades():
    """Show protection, antivirus, and password options for one device."""
    if not game or selected_device not in game["devices"]:
        return

    device = game["devices"][selected_device]
    draw_header(
        f"{selected_device} UPGRADES",
        f"FUNDING: £{game['funding']}  |  IMPROVE THIS DEVICE"
    )
    draw_panel((50, 145, screen.get_width() - 100, 420), CYAN, (8, 15, 20))

    draw_panel((80, 160, 935, 70), CYAN, (15, 23, 26), 1)
    draw_upgrade_meter(
        "RISK", device["infection"], (110, 170, 335),
        get_risk_color(device["infection"])
    )
    draw_upgrade_meter(
        "PROTECTION", device["protection"], (600, 170, 350), CYAN
    )

    protection_label = (
        "MAX"
        if device["protection"] >= 100
        else (
            "NEED £10"
            if game["funding"] < 10
            else "PROTECT +10 | £10"
        )
    )
    antivirus_label = (
        "INSTALLED"
        if device["antivirus"]
        else (
            "NEED £20"
            if game["funding"] < 20
            else "BUY ANTIVIRUS | £20"
        )
    )
    password_label = (
        "SECURED"
        if device["password"]
        else (
            "NEED £15"
            if game["funding"] < 15
            else "BUY PASSWORD | £15"
        )
    )

    upgrade_rows = [
        (
            "PROTECTION",
            "Adds 10 protection to this device.",
            protection_label,
            "protect_device_" + selected_device,
            "+",
            GREY
            if device["protection"] >= 100 or game["funding"] < 10
            else GREEN
        ),
        (
            "ANTIVIRUS",
            "Slows infections and blocks Trojan attacks.",
            antivirus_label,
            "buy_antivirus",
            "AV",
            GREY
            if device["antivirus"] or game["funding"] < 20
            else CYAN
        ),
        (
            "PASSWORD",
            "Lowers infection growth and chance.",
            password_label,
            "improve_password",
            "PW",
            GREY
            if device["password"] or game["funding"] < 15
            else PINK
        )
    ]
    for index, (name, description, label, action, icon, accent) in enumerate(upgrade_rows):
        y = 245 + index * 78
        draw_panel((80, y, 935, 68), accent, (15, 23, 26), 1)
        pygame.draw.circle(screen, accent, (120, y + 34), 19, 2)
        draw_text(icon, SMALL, accent, 120, y + 34, center=True)
        draw_text(name, SMALL, accent, 155, y + 10)
        draw_text(description, SMALL, WHITE, 155, y + 36)
        add_button(
            label,
            (690, y + 8, 300, 52),
            action,
            accent,
            SMALL
        )

    add_button(
        "BACK TO DEVICES",
        (screen.get_width() // 2 - 180, 505, 360, 52),
        "upgrades", WHITE
    )
    draw_sound_button()


def draw_recovery():
    """Show how many recoveries remain and offer the recovery action."""
    draw_header("RECOVERY", f"RECOVERIES AVAILABLE: {game['recoveries'] if game else 0}")
    draw_panel((screen.get_width() // 2 - 350, 150, 700, 390), CYAN)
    draw_text("Use one recovery to reset the first item at 100% risk.", FONT, WHITE,
              screen.get_width() // 2, 220, center=True)
    add_button("USE RECOVERY", (screen.get_width() // 2 - 180, 300, 360, 58),
               "recover_system", CYAN)
    add_button("BACK TO DASHBOARD", (screen.get_width() // 2 - 180, 410, 360, 58),
               "game", GREEN)
    draw_sound_button()


def draw_threats():
    """List infection levels and warning states for network assets."""
    draw_header("DEVICE STATUS", "RISK LEVELS")
    draw_panel((screen.get_width() // 2 - 350, 145, 700, 420), ORANGE)

    y = 175
    if game:
        assets = list(game["devices"].items())
        assets.extend(game["infrastructure"].items())
        assets.append(("Database", game["database"]))
        for name, item in assets:
            risk = item["infection"]
            status = "NEEDS HELP" if risk >= 100 else "HIGH RISK" if risk >= 75 else "WATCH" if risk > 0 else "SAFE"
            draw_text(
                f"{name}: {risk}%  {status}",
                SMALL, WHITE,
                screen.get_width() // 2 - 280, y
            )
            y += 35

    add_button("BACK TO DASHBOARD", (screen.get_width() // 2 - 180, 500, 360, 58),
               "game", GREEN)
    draw_sound_button()
 
 
# ---------------------------------
# NAVIGATION / ACTIONS
# ---------------------------------
 
def change_lb(direction):
    """Move the leaderboard selection one difficulty in either direction."""
    global leaderboard_difficulty
 
    index = DIFFICULTIES.index(leaderboard_difficulty)
 
    leaderboard_difficulty = DIFFICULTIES[
        (index + direction) % len(DIFFICULTIES)
    ]
 
 
def handle_action(action):
    """Apply a button action by changing game data or switching screens."""
    global screen_name, difficulty, game, selected_device, game_over
    global DATABASE_STATIC_ENABLED, COLOUR_BLIND_ENABLED
    global leaderboard_difficulty, player_name, final_score
    global score_entry_message, notice_timer
    global next_wave_press_count, next_wave_press_started
    global fullscreen, display_surface, running
    global settings_return_screen

    modal_actions = (
        "email_open", "email_ignore", "email_report", "email_scan"
    )
    if action != "attack" and action not in modal_actions:
        next_wave_press_count = 0
        next_wave_press_started = 0
 
    if action == "quit":
        running = False
        return
    if action == "database_static_toggle":
        DATABASE_STATIC_ENABLED = not DATABASE_STATIC_ENABLED
        if not DATABASE_STATIC_ENABLED:
            arcade_audio.stop_database_static()
        show_notice(
            "Database static enabled"
            if DATABASE_STATIC_ENABLED
            else "Database static disabled"
        )
        return
    if action == "colour_blind_toggle":
        COLOUR_BLIND_ENABLED = not COLOUR_BLIND_ENABLED
        PROGRESSION["colour_blind"] = COLOUR_BLIND_ENABLED
        apply_colour_blind_palette()
        save_progression()
        show_notice(
            "Colour blind palette enabled"
            if COLOUR_BLIND_ENABLED
            else "Standard palette restored"
        )
        play_sound("menu_select")
        return
    if action == "email_scan":
        if not game or not game["pending_email"]:
            show_notice("There is no email to scan")
        elif game["email_scanner_used"]:
            show_notice("Email scanner already used this run")
        elif game["funding"] < EMAIL_SCANNER_COST:
            show_notice(f"Need £{EMAIL_SCANNER_COST} to scan this email")
        else:
            game["funding"] -= EMAIL_SCANNER_COST
            game["email_scanner_used"] = True
            if game["pending_email"]["fake"]:
                game["email_scanner_result"] = (
                    "SCANNER ALERT: Requests sensitive account or personal data."
                )
            else:
                game["email_scanner_result"] = (
                    "SCANNER: No request for sensitive information detected."
                )
            play_sound("upgrade")
            show_notice("Email scan complete")
        return
    if action == "buy_threat_monitor":
        if not game:
            show_notice("Start a game before buying the threat monitor")
        elif game["threat_monitor"]:
            show_notice("Threat monitor is already active")
        elif game["funding"] < THREAT_MONITOR_COST:
            show_notice(f"Need £{THREAT_MONITOR_COST} for the threat monitor")
        else:
            game["funding"] -= THREAT_MONITOR_COST
            game["threat_monitor"] = True
            play_sound("upgrade")
            show_notice("Threat monitor activated for this run")
        return

    # Save the finished run's score, then move to the leaderboard.
    if action == "submit_score":
        name = player_name.strip()
        if not name:
            score_entry_message = "Type your name before saving your score."
            return
        add_score(name, difficulty, final_score)
        leaderboard_difficulty = difficulty
        screen_name = "leaderboard"
        return
 
    if action == "menu":
        screen_name = "menu"
        play_sound("back")

    elif action == "settings":
        settings_return_screen = (
            "game" if screen_name == "game" else "menu"
        )
        screen_name = "settings"
        play_sound("menu_select")

    elif action == "settings_back":
        screen_name = settings_return_screen

    elif action == "pause":
        if game and not game["game_over"]:
            screen_name = "pause"
            play_sound("menu_select")

    elif action == "resume":
        screen_name = "game"
        play_sound("back")

    elif action == "difficulty":
        screen_name = "difficulty"
        play_sound("new_game")
 
    elif action == "leaderboard":
        screen_name = "leaderboard"
        play_sound("leaderboard_open")
 
    elif action == "how":
        screen_name = "how"
        play_sound("how_to_play")
 
    elif action.startswith("diff_"):
        # Start a new run at the chosen difficulty and show its tutorial.
        difficulty = action.split("_", 1)[1]
        game = create_game(difficulty)
        game_over = False
        player_name = ""
        final_score = 0
        score_entry_message = ""
        screen_name = "tutorial"
        play_sound(f"difficulty_{difficulty.lower()}")
        show_notice(f"{difficulty} tutorial")

    elif action == "tutorial_protect":
        if game and not game["tutorial_protection_bought"]:
            pc = game["devices"]["PC"]
            if game["funding"] < 10:
                show_notice("Not enough funding for PC protection")
            else:
                game["funding"] -= 10
                pc["protection"] = min(100, pc["protection"] + 10)
                pc["infection"] = 9
                game["tutorial_protection_bought"] = True
                play_sound("protection_up")
                show_notice("PC protection installed")

    elif action == "tutorial_continue":
        if game and game["tutorial_protection_bought"]:
            game["tutorial_complete"] = True
            screen_name = "game"
            play_sound("game_start")
            show_notice("Defend the network and watch for email alerts")
 
    elif action == "lb_prev":
        change_lb(-1)
        play_sound("click")
 
    elif action == "lb_next":
        change_lb(1)
        play_sound("click")
 
    elif action == "upgrades":
        screen_name = "upgrades"
        play_sound("menu_select")
 
    elif action == "network_upgrades":
        screen_name = "network_upgrades"
        play_sound("menu_select")

    elif action == "recovery":
        screen_name = "recovery"
        play_sound("menu_select")
 
    elif action == "threats":
        screen_name = "threats"
        play_sound("critical_alert")
 
    elif action in ("email_open", "email_ignore", "email_report"):
        # Resolve the email choice before returning to the dashboard.
        if game and game["pending_email"]:
            email = game["pending_email"]
            if action == "email_report":
                security_key = generate_security_key()
                report_type = (
                    "Correct phishing report"
                    if email["fake"]
                    else "Legitimate email incorrectly reported"
                )
                send_security_report_email(report_type, security_key)
                if email["fake"]:
                    record_email_activity("correct_reports")
                    reward = random.choice(("recovery", "funding"))
                    if reward == "recovery":
                        game["recoveries"] += 1
                        reward_message = "+1 recovery"
                    else:
                        funding_reward = random.randint(10, 25)
                        game["funding"] += funding_reward
                        reward_message = f"£{funding_reward} funding"
                    play_sound("phishing_success")
                    show_notice(
                        f"Correct! Suspicious email reported. {reward_message}"
                    )
                else:
                    record_email_activity("incorrect_reports")
                    play_sound("phishing_failure")
                    show_notice("This email was legitimate. No recovery earned.")
            elif action == "email_open":
                if email["fake"]:
                    record_email_activity("phishing_emails_opened")
                    name = random.choice(list(game["devices"]))
                    device = game["devices"][name]
                    infection_before = device["infection"]
                    infection_amount = random.randint(5, 10)
                    change_infection(device, infection_amount)
                    actual_increase = device["infection"] - infection_before
                    play_sound("phishing_failure")
                    show_notice(
                        f"Phishing email! {name} infection +{actual_increase}%"
                    )
                else:
                    record_email_activity("legitimate_emails_opened")
                    security_key = generate_security_key()
                    send_security_report_email(
                        "Legitimate email opened",
                        security_key
                    )
                    reward = random.choice(("recovery", "funding"))
                    if reward == "recovery":
                        game["recoveries"] += 1
                        reward_message = "+1 recovery"
                    else:
                        funding_reward = random.randint(10, 25)
                        game["funding"] += funding_reward
                        reward_message = f"£{funding_reward} funding"
                    play_sound("phishing_success")
                    show_notice(
                        f"Legitimate email opened. {reward_message}"
                    )
            else:
                record_email_activity("emails_ignored")
                security_key = generate_security_key()
                send_security_report_email(
                    "Email ignored",
                    security_key
                )
                show_notice("Email ignored. No change.")

            game["pending_email"] = None
            game["email_scanner_result"] = None
            screen_name = "game"
            if next_wave_press_count:
                next_wave_press_started = pygame.time.get_ticks()
        else:
            screen_name = "game"

    elif action.startswith("device_"):
        selected_device = action.split("_", 1)[1]
        screen_name = "device_upgrades"
        play_sound("menu_select")

    elif action.startswith("protect_device_"):
        protect_device(action[len("protect_device_"):])

    elif action == "buy_antivirus":
        buy_antivirus()

    elif action == "improve_password":
        improve_password()

    elif action.startswith("protect_") and action[8:] in ("router", "switch", "network"):
        protect_infrastructure(action[8:].title())

    elif action == "upgrade_database":
        upgrade_database()

    elif action == "recover_system":
        recover_infected_systems()

    elif action == "game":
        screen_name = "game"

    elif action == "attack":
        # Resolve one wave, award funding, and check for events or game over.
        if game and not game["game_over"]:
            now = pygame.time.get_ticks()
            elapsed = now - next_wave_press_started
            if (
                next_wave_press_count == 0
                or elapsed < 0
                or elapsed > NEXT_WAVE_PRESS_WINDOW_MS
            ):
                next_wave_press_count = 1
                next_wave_press_started = now
            else:
                next_wave_press_count += 1

            if next_wave_press_count >= NEXT_WAVE_TROJAN_PRESSES:
                next_wave_press_count = 0
                next_wave_press_started = 0
                trigger_trojan()
                return

            play_sound("wave_start")
            malware_attack()
            income = funding_income()
            play_sound("funding")
            show_notice(f"Wave {game['wave']} complete - income £{income}")

            if game["database"]["infection"] >= 100:
                if game["backup_available"] and not game["backup_used"]:
                    game["database"]["infection"] = 25
                    game["backup_used"] = True
                    play_sound("backup_activated")
                    show_notice("Backup database restored")
                elif not game["emergency_restart_used"]:
                    for item in game["infrastructure"].values():
                        item["infection"] = 0
                    game["database"]["infection"] = 0
                    game["emergency_restart_used"] = True
                    game["restart_protection"] = 2
                    play_sound("emergency_restart")
                    show_notice("Emergency restart saved the network")
                else:
                    game["game_over"] = True
                    game_over = True
                    final_score = max(0, game["wave"] - 1)
                    player_name = ""
                    score_entry_message = ""
                    screen_name = "score_entry"
                    play_sound("game_over")

            if not game["game_over"]:
                game["wave"] += 1
                event_roll = random.random()
                if event_roll < TROJAN_EVENT_CHANCE:
                    trigger_trojan()
                elif event_roll < TROJAN_EVENT_CHANCE + EMAIL_EVENT_CHANCE:
                    game["pending_email"] = select_difficulty_email(
                        game["difficulty"]
                    )
                    game["email_scanner_result"] = None
                    screen_name = "email"
                    notice_timer = 0
 
    elif action == "fullscreen":
        # Switch between the resizable window and the full display.
        fullscreen = not fullscreen
 
        if fullscreen:
            display_surface = pygame.display.set_mode(
                (0, 0), pygame.FULLSCREEN
            )
        else:
            display_surface = pygame.display.set_mode(
                (WIDTH, HEIGHT), pygame.RESIZABLE
            )
 
 
# ---------------------------------
# MAIN LOOP
# ---------------------------------

def handle_name_input(event):
    """Update the leaderboard name field from a keyboard event."""
    global player_name, score_entry_message

    if event.key == pygame.K_BACKSPACE:
        player_name = player_name[:-1]
        score_entry_message = ""
    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
        handle_action("submit_score")
    elif (
        event.unicode
        and event.unicode.isprintable()
        and len(player_name) < MAX_PLAYER_NAME_LENGTH
    ):
        player_name += event.unicode
        score_entry_message = ""


# Start the music, then redraw the current screen and handle input each frame.
running = True
arcade_audio.start_music()
play_sound("boot")
 
while running:
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    if DAILY_ACTIVITY["date"] != today:
        reset_daily_activity()
    if (
        now.hour >= 17
        and DAILY_SUMMARY_SENT_DATE != today
        and send_daily_activity_summary()
    ):
        DAILY_SUMMARY_SENT_DATE = today
        reset_daily_activity()

    database_infection = (
        game["database"]["infection"]
        if (
            DATABASE_STATIC_ENABLED
            and game is not None
            and not game["game_over"]
        )
        else 0
    )
    arcade_audio.set_database_static(database_infection)

    # Rebuild clickable regions before drawing the screen for this frame.
    hitboxes = []
    draw_circuit_background()
 
    # Draw only the screen named by the current menu/game state.
    if screen_name == "menu":
        draw_menu()
 
    elif screen_name == "settings":
        draw_settings()

    elif screen_name == "pause":
        draw_pause()


    elif screen_name == "difficulty":
        draw_difficulty()
 
    elif screen_name == "leaderboard":
        draw_leaderboard()

    elif screen_name == "score_entry":
        draw_score_entry()
 
    elif screen_name == "how":
        draw_how()
 
    elif screen_name == "tutorial":
        draw_tutorial()

    elif screen_name == "game":
        draw_game()
 
    elif screen_name == "upgrades":
        draw_upgrades()

    elif screen_name == "network_upgrades":
        draw_network_upgrades()

    elif screen_name == "device_upgrades":
        draw_device_upgrades()
 
    elif screen_name == "recovery":
        draw_recovery()
 
    elif screen_name == "threats":
        draw_threats()

    elif screen_name == "email":
        draw_email()

    draw_database_corruption()
    if screen_name == "game":
        draw_game_hint()

    # Show short-lived messages such as purchase results or warnings.
    if notice_timer > 0:
        notice_timer -= clock.get_time() / 1000
 
        draw_panel(
            (screen.get_width() // 2 - 210,
             screen.get_height() - 135, 420, 55),
            PINK
        )
 
        draw_text(
            notice, SMALL, WHITE,
            screen.get_width() // 2,
            screen.get_height() - 108,
            center=True
        )
 
    # Play one hover sound when the pointer first enters a button.
    mouse_pos = window_to_canvas(pygame.mouse.get_pos())
 
    current_hover = next(
        (label for rect, action, label in hitboxes
         if rect.collidepoint(mouse_pos)),
        None
    )
 
    if current_hover != hovered_button and current_hover is not None:
        play_sound("hover")
 
    hovered_button = current_hover
 
    # Handle keyboard, mouse, resize, and close events.
    for event in pygame.event.get():
 
        if event.type == pygame.QUIT:
            running = False
 
        elif event.type == pygame.KEYDOWN:
            if screen_name == "score_entry":
                handle_name_input(event)
            elif screen_name == "email":
                if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    handle_action("email_ignore")
                elif event.key == pygame.K_F11:
                    handle_action("fullscreen")
            elif event.key == pygame.K_ESCAPE:
                if screen_name == "game":
                    handle_action("pause")
                elif screen_name == "pause":
                    handle_action("resume")
                elif screen_name == "device_upgrades":
                    handle_action("upgrades")
                elif screen_name == "network_upgrades":
                    handle_action("upgrades")
                elif screen_name == "settings":
                    handle_action("settings_back")
                else:
                    screen_name = "menu"
                    play_sound("select")
            elif event.key == pygame.K_p:
                if screen_name == "game":
                    handle_action("pause")
                elif screen_name == "pause":
                    handle_action("resume")
 
            elif event.key == pygame.K_F11:
                handle_action("fullscreen")
 
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            play_sound("click")
            mouse_position = window_to_canvas(event.pos)
 
            for rect, action, label in hitboxes:
                if rect.collidepoint(mouse_position):
                    if action in ("volume_slider", "settings_volume_slider"):
                        volume_slider_dragging = True
                        if action == "settings_volume_slider":
                            volume_slider_bounds = (
                                screen.get_width() // 2 - 285,
                                560
                            )
                        else:
                            volume_slider_bounds = (
                                screen.get_width() - 200,
                                130
                            )
                        set_sound_volume_from_x(
                            mouse_position[0],
                            volume_slider_bounds[0],
                            volume_slider_bounds[1]
                        )
                    else:
                        handle_action(action)
                    break

        elif event.type == pygame.MOUSEMOTION and volume_slider_dragging:
            mouse_position = window_to_canvas(event.pos)
            if volume_slider_bounds is not None:
                set_sound_volume_from_x(
                    mouse_position[0],
                    volume_slider_bounds[0],
                    volume_slider_bounds[1]
                )

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            volume_slider_dragging = False
            volume_slider_bounds = None
 
        elif event.type == pygame.VIDEORESIZE and not fullscreen:
            display_surface = pygame.display.set_mode(
                event.size, pygame.RESIZABLE
            )
 
    # Scale the fixed canvas to the window and display the completed frame.
    scaled_width, scaled_height, offset_x, offset_y = canvas_viewport()
    scaled_screen = pygame.transform.smoothscale(
        screen, (scaled_width, scaled_height)
    )
    display_surface.fill(BLACK)
    display_surface.blit(scaled_screen, (offset_x, offset_y))
    pygame.display.flip()
    clock.tick(60)
 
 
# Shut down audio, Pygame, and the optional local leaderboard server.
arcade_audio.stop_music()
arcade_audio.stop_database_static()
pygame.quit()
if LEADERBOARD_SERVER is not None:
    LEADERBOARD_SERVER.shutdown()
    LEADERBOARD_SERVER.server_close()
sys.exit()
