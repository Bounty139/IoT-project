"""Example inbox messages used by the Cyber Defender game."""

from datetime import date
import random

# Add authored email dictionaries with fake, sender, department, subject, and body.
# Phishing examples may also set obvious to control difficulty selection.

_AUTHORED_EMAILS = [
    {
        "fake": True,
        "obvious": True,
        "sender": "Mia Carter",
        "department": "Parcel Delivery",
        "subject": "Delivery confirmation needed",
        "body": "Hi, we couldn’t match a parcel to today’s delivery schedule. Reply by 5 pm so we can arrange what happens next. Thanks, Parcel Desk."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Jordan Lee",
        "department": "Game Account Support",
        "subject": "Suspicious login: verify now",
        "body": "Hello, a sign-in from a new device was flagged on your game account yesterday. Reply before 4 pm to say whether you recognise it. Regards, Account Team."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Ben Dover",
        "department": "Testing Department",
        "subject": "Payroll record needs your bank details",
        "body": "Hi, one payroll entry is still marked for review before this month’s run. Please reply today so we can finish checking it. Thanks, Payroll."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Priya Shah",
        "department": "Staff Services",
        "subject": "Staff identity review",
        "body": "Hello, we’re reviewing staff records this afternoon and your entry is still outstanding. Please reply before close of business. Regards, Staff Services."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Anthony Orajiaka",
        "department": "Software Updates",
        "sender_email": "anthony.orajiaka@software-notices.example",
        "subject": "Security update requires login",
        "body": "Hi, we’re preparing an update for the shared computers. Could you reply to confirm your device before today’s sync? Thanks, Software Team."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Morgan Reed",
        "department": "IT Service Desk",
        "subject": "Storage access expires tonight",
        "body": "Hi, we couldn’t confirm which shared folder your group uses. Reply today to keep access from expiring. Regards, Storage Support."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Alex Morgan",
        "department": "Document Sharing",
        "subject": "Shared file access",
        "body": "Hello, a document was shared with your group, but the access list looks incomplete. Reply by 3 pm and I’ll add the names. Thanks, Documents Team."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Taylor Quinn",
        "department": "Rewards Desk",
        "subject": "Prize claim information",
        "body": "Hi, a reward has been set aside following this week’s club event. Reply by Friday and I can confirm how to collect it. Cheers, Rewards Desk."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Robin Ellis",
        "department": "Payroll",
        "subject": "Direct deposit profile review",
        "body": "Hi, we noticed a change to a payroll profile, but this message doesn’t include a reference or context. Reply today to confirm whether it’s expected. Regards, Payroll."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Cameron Blake",
        "department": "Cloud Services",
        "subject": "Storage account review",
        "body": "Hello, we’re reviewing team storage before the next sync. Could you reply to confirm that your group still uses the shared folder? Thanks, Cloud Services."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Lee Jordan",
        "department": "Finance Office",
        "subject": "Expense reimbursement check",
        "body": "Hi, your travel expense reimbursement is due in Friday’s payment run. Please reply today if you have a question about its status. Thanks, Finance."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Skyler Wood",
        "department": "Mail Services",
        "subject": "Mailbox access review",
        "body": "Hello, a mailbox permission change is waiting. Please reply before the end of the day to confirm you requested it. Regards, Mail Services."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Parker Reed",
        "department": "Account Services",
        "subject": "Verify account ownership",
        "body": "Hi, we’re reviewing accounts that haven’t been used recently. Reply by 4 pm to confirm you still need access. Thanks, Account Services."
    },
    {
        "fake": True,
        "obvious": True,
        "sender": "Jamie Fox",
        "department": "Travel Claims",
        "subject": "Travel expense payment",
        "body": "Hello, we have a travel claim from last week with no reference attached. Could you reply before Friday so we can finish the review? Regards, Travel Claims."
    },
    {
        "fake": True,
        "obvious": False,
        "sender": "Cory Hayes",
        "department": "Records Office",
        "subject": "Records access confirmation",
        "body": "Hi, a records access change is still waiting for confirmation. Could you let us know by the end of the day whether you expected it? Thanks, Records Office."
    },
    {
        "fake": False,
        "sender": "Jamie Patel",
        "department": "Library Services",
        "subject": "Your book return reminder",
        "body": "Hi, a book borrowed on your account is due next week. You can check the return date in the library app or at the front desk. Thanks, Jamie."
    },
    {
        "fake": False,
        "sender": "Casey Nguyen",
        "department": "IT Support",
        "subject": "Planned network maintenance",
        "body": "Hello, a short network maintenance window is planned for this evening. A few services may pause briefly; no action is needed. Regards, Casey."
    },
    {
        "fake": False,
        "sender": "Riley Brooks",
        "department": "Gaming Club",
        "subject": "Friday's session",
        "body": "Hi everyone, Friday’s gaming session starts at 3:30 pm in the usual room. Bring a controller if you have one. See you there, Riley."
    },
    {
        "fake": False,
        "sender": "Sam Taylor",
        "department": "Sports Centre",
        "subject": "Booking confirmation",
        "body": "Hi, your sports centre booking is confirmed. The time and court details are in your booking confirmation. Best, Sam."
    },
    {
        "fake": False,
        "sender": "Avery Green",
        "department": "Library Services",
        "subject": "Study room reservation",
        "body": "Hello, your study room is booked for Thursday at 2 pm. You can review or cancel it through the library website you normally use. Regards, Avery."
    },
    {
        "fake": False,
        "sender": "Jamie Wilson",
        "department": "Student Services",
        "subject": "Updated term dates",
        "body": "Hi, the updated term dates are now on the student portal. Use your usual bookmark if you need to check your timetable. Best, Jamie."
    },
    {
        "fake": False,
        "sender": "Drew Parker",
        "department": "IT Support",
        "subject": "Password safety reminder",
        "body": "Hello, a quick reminder that support staff will never ask you to email a password or sign-in code. Contact the help desk using the staff directory if you need help. Thanks, Drew."
    },
    {
        "fake": False,
        "sender": "Harper Lane",
        "department": "Sports Centre",
        "subject": "Pool opening hours",
        "body": "Hi, the pool opens at 8 am on Saturday. Please check the sports centre noticeboard for any later changes. Thanks, Harper."
    },
    {
        "fake": False,
        "sender": "Noah Kim",
        "department": "Facilities",
        "subject": "Building access schedule",
        "body": "Hello, the east entrance will be closed on Monday morning for maintenance. Please use the main entrance. Regards, Noah."
    },
    {
        "fake": False,
        "sender": "Morgan Ellis",
        "department": "Course Office",
        "subject": "Workshop materials",
        "body": "Hi, the slides from this week’s workshop are available in the course area. Open the course site through your usual bookmark. Best, Morgan."
    },
    {
        "fake": False,
        "sender": "Reese Taylor",
        "department": "Student Services",
        "subject": "Campus map update",
        "body": "Hello, the campus map now includes the new study spaces. You can find it on the student services page. Thanks, Reese."
    },
    {
        "fake": False,
        "sender": "Alex Chen",
        "department": "Library Services",
        "subject": "Library hours this weekend",
        "body": "Hi, the library will be open from 9 am to 5 pm this weekend. The opening hours are also posted at the entrance. Best, Alex."
    },
    {
        "fake": False,
        "sender": "Finley Rose",
        "department": "IT Support",
        "subject": "Scheduled computer room maintenance",
        "body": "Hello, Computer Room 2 will be unavailable on Wednesday morning for planned maintenance. The other study rooms remain open. Regards, Finley."
    },
    {
        "fake": False,
        "sender": "Rowan Bell",
        "department": "Sports Centre",
        "subject": "Club registration dates",
        "body": "Hi, sports club registration opens next Monday. Details and session times are on the centre noticeboard. Thanks, Rowan."
    },
    {
        "fake": False,
        "sender": "Kai Murphy",
        "department": "Course Office",
        "subject": "Group project meeting",
        "body": "Hi everyone, your project group is meeting in Room 14 on Friday at 1:30 pm. Contact your tutor if the time doesn’t work. Thanks, Kai."
    }
]

_PHISHING_TRAINING_TEMPLATES = (
    (
        "Student Services",
        "Unexpected timetable change",
        "Hi, I’m updating next week’s timetable. The {activity} has moved to {day}, {date}, at {location}. Could you reply before 3 pm so I can confirm the change? Thanks, Student Services.",
        True
    ),
    (
        "Parcel Delivery",
        "Delivery update without a reference",
        "Hello, a delivery for the {activity} is showing without a reference. Our note lists {location} as the delivery point for {day}, {date}. Please reply today if you’re expecting it. Regards, Parcel Desk.",
        True
    ),
    (
        "Document Sharing",
        "Shared-file notice from an unfamiliar sender",
        "Hi, I’ve shared the {activity} notes for {day}, {date}, but your group wasn’t on the list I was given. The shared copy is listed under {location}. Can you reply to confirm who should be included? Thanks, Documents Team.",
        False
    ),
    (
        "IT Service Desk",
        "Urgent account review",
        "Good morning, our records show the {activity} entry for {day}, {date}, at {location} is still pending. Please confirm by 3 pm today so we can close the review. Thanks, Support.",
        True
    ),
    (
        "Rewards Desk",
        "Prize announcement with no details",
        "Hello, your name came up for a reward after the {activity} at {location} on {day}, {date}. Reply by Friday and I’ll send the details. Best, Rewards Team.",
        True
    ),
    (
        "Finance Office",
        "Unplanned payment query",
        "Hi, I’m reconciling the {activity} schedule for {day}, {date}, at {location}, and one entry has no reference. Do you recognise it? Please get back to me today. Thanks, Finance.",
        False
    ),
    (
        "Staff Services",
        "Private request from a supposed colleague",
        "Hey, could you keep the {activity} change for {day}, {date}, at {location} between us until I’ve updated the list? I’ll explain later. Thanks.",
        False
    ),
    (
        "Course Office",
        "Meeting update that conflicts with the calendar",
        "Hi, the {activity} meeting for {day}, {date}, has moved to {location}. Please confirm you’ve seen this before I update the calendar. Cheers, Course Office.",
        False
    ),
    (
        "Account Services",
        "Vague access notice",
        "Hello, the access list for the {activity} at {location} on {day}, {date}, is being refreshed this afternoon. Reply if you need to stay on it. Regards, Account Services.",
        False
    ),
    (
        "Software Updates",
        "Unfamiliar software announcement",
        "Hi, the usual {activity} update at {location} is being replaced before {day}, {date}. Reply to confirm you’ve seen the new arrangement so we can close the ticket. Thanks, Software Team.",
        True
    )
)

_LEGITIMATE_TRAINING_TEMPLATES = (
    (
        "Library Services",
        "Library opening hours",
        "Hi, the library will be open from 9 am to 5 pm on {day}, {date}. The service desk at {location} has the same hours. Best, {sender}."
    ),
    (
        "Sports Centre",
        "Club registration dates",
        "Hello, registration for the {activity} opens on {date}. The first session is at {location}; times are on the sports centre noticeboard. Thanks, {sender}."
    ),
    (
        "Course Office",
        "Project meeting reminder",
        "Hi everyone, the project group is meeting on {day}, {date}, at 1:30 pm in {location}. The class timetable has the same details. Thanks, {sender}."
    ),
    (
        "IT Support",
        "Planned computer room maintenance",
        "Hello, Computer Room 2 at {location} will be unavailable on the morning of {date} for planned maintenance. The other study rooms remain open. Regards, {sender}."
    ),
    (
        "Facilities",
        "Building access schedule",
        "Hi, the east entrance by {location} will be closed on the morning of {date} for maintenance. Please use the main entrance. Thanks, {sender}."
    ),
    (
        "Student Services",
        "Updated term dates",
        "Hello, the updated term dates were posted on {date}. A copy is also available at {location}. Please use your usual bookmark to check the student portal. Best, {sender}."
    ),
    (
        "Gaming Club",
        "Friday's gaming session",
        "Hi, the gaming club is meeting on {day}, {date}, at 3:30 pm in {location}. Bring a controller if you have one. See you there, {sender}."
    ),
    (
        "Library Services",
        "Study room reservation",
        "Hello, your study room is booked for {day}, {date}, at 2 pm in {location}. You can review the booking through the library service you normally use. Regards, {sender}."
    ),
    (
        "Sports Centre",
        "Pool opening hours",
        "Hi, the pool at {location} opens at 8 am on {day}, {date}. Please check the sports centre noticeboard for any later changes. Thanks, {sender}."
    ),
    (
        "IT Support",
        "Password safety reminder",
        "Hello, a quick reminder that support staff will never ask you to email a password or sign-in code. The notice was posted on {date}; the help desk is at {location}. Best, {sender}."
    )
)


TOTAL_EMAIL_COUNT = 100_000_000_000

_AUTHORED_PHISHING_COUNT = sum(
    email["fake"] for email in _AUTHORED_EMAILS
)
_AUTHORED_LEGITIMATE_COUNT = len(_AUTHORED_EMAILS) - _AUTHORED_PHISHING_COUNT
if _AUTHORED_PHISHING_COUNT != _AUTHORED_LEGITIMATE_COUNT:
    raise ValueError("Authored emails must be balanced by classification")

_GENERATED_CASES_PER_CLASS = (
    TOTAL_EMAIL_COUNT // 2 - _AUTHORED_PHISHING_COUNT
)
if TOTAL_EMAIL_COUNT % 2 or _GENERATED_CASES_PER_CLASS < 0:
    raise ValueError("Email pool size must be even and fit the authored examples")

_TRAINING_SENDERS = tuple(
    f"{first_name} {last_name}"
    for first_name in ("Avery", "Casey", "Drew", "Finley", "Harper")
    for last_name in (
        "Brooks", "Carter", "Chen", "Ellis", "Green",
        "Kim", "Lane", "Murphy", "Patel", "Taylor"
    )
)

_TRAINING_ACTIVITIES = (
    "library study session", "sports club practice",
    "computer room booking", "group project meeting",
    "campus map update", "club registration",
    "building maintenance", "course workshop",
    "pool opening", "gaming club session"
)


def _generate_training_email(case_number, fake):
    """Create one uniquely referenced training email without storing the pool."""
    sender = _TRAINING_SENDERS[(case_number - 1) % len(_TRAINING_SENDERS)]
    current_date = date.today()
    day = current_date.strftime("%A")
    date_label = current_date.strftime("%d %B %Y")
    activity = _TRAINING_ACTIVITIES[(case_number - 1) % len(_TRAINING_ACTIVITIES)]
    building = chr(ord("A") + ((case_number - 1) // 50) % 20)
    room = 100 + (case_number - 1) % 50
    location = f"Building {building}, Room {room}"
    reference = f"{'PH' if fake else 'LG'}-{case_number:010d}"

    if fake:
        department, subject, body, obvious = _PHISHING_TRAINING_TEMPLATES[
            (case_number - 1) % len(_PHISHING_TRAINING_TEMPLATES)
        ]
        formatted_body = body.format(
            activity=activity,
            day=day,
            date=date_label,
            location=location
        )
        return {
            "fake": True,
            "obvious": obvious,
            "sender": sender,
            "department": department,
            "subject": (
                f"{subject} — {activity.title()}, {date_label} "
                f"({location}) [Ref {reference}]"
            ),
            "body": f"{formatted_body}\nMessage reference: {reference}."
        }

    department, subject, body = _LEGITIMATE_TRAINING_TEMPLATES[
        (case_number - 1) % len(_LEGITIMATE_TRAINING_TEMPLATES)
    ]
    formatted_body = body.format(
        activity=activity,
        day=day,
        date=date_label,
        location=location,
        sender=sender
    )
    return {
        "fake": False,
        "sender": sender,
        "department": department,
        "subject": (
            f"{subject} — {activity.title()}, {date_label} "
            f"({location}) [Ref {reference}]"
        ),
        "body": f"{formatted_body}\nMessage reference: {reference}."
    }


class EmailPool:
    """A lazily generated, indexable pool of balanced email examples."""

    def __len__(self):
        return TOTAL_EMAIL_COUNT

    def __getitem__(self, index):
        if isinstance(index, slice):
            raise TypeError("Use integer indexes; slicing the full email pool is not supported")
        if not isinstance(index, int):
            raise TypeError("Email indexes must be integers")
        if index < 0:
            index += TOTAL_EMAIL_COUNT
        if index < 0 or index >= TOTAL_EMAIL_COUNT:
            raise IndexError("Email index out of range")

        if index < len(_AUTHORED_EMAILS):
            return dict(_AUTHORED_EMAILS[index])

        generated_index = index - len(_AUTHORED_EMAILS)
        if generated_index < _GENERATED_CASES_PER_CLASS:
            return _generate_training_email(generated_index + 1, True)
        return _generate_training_email(
            generated_index - _GENERATED_CASES_PER_CLASS + 1,
            False
        )

    def __iter__(self):
        raise TypeError(
            "EMAILS is lazy and too large to iterate; use integer indexing "
            "or EMAILS.sample()."
        )

    def sample(self, fake, obvious=None):
        """Uniformly sample one authored or generated email matching the filters."""
        authored = [
            email for email in _AUTHORED_EMAILS
            if email["fake"] == fake
            and (obvious is None or email.get("obvious", False) == obvious)
        ]

        if fake:
            templates = [
                (index, template)
                for index, template in enumerate(_PHISHING_TRAINING_TEMPLATES)
                if obvious is None or template[3] == obvious
            ]
        else:
            templates = list(enumerate(_LEGITIMATE_TRAINING_TEMPLATES))

        template_count = (
            len(_PHISHING_TRAINING_TEMPLATES)
            if fake else len(_LEGITIMATE_TRAINING_TEMPLATES)
        )
        template_cases = [
            (
                index,
                (max(0, _GENERATED_CASES_PER_CLASS - 1 - index)
                 // template_count) + 1
            )
            for index, _ in templates
        ]
        generated_count = sum(count for _, count in template_cases)
        choice = random.randrange(len(authored) + generated_count)
        if choice < len(authored):
            return dict(authored[choice])

        choice -= len(authored)
        for template_index, count in template_cases:
            if choice < count:
                case_number = template_index + choice * template_count + 1
                return _generate_training_email(case_number, fake)
            choice -= count
        raise RuntimeError("Could not select an email from the generated pool")


EMAILS = EmailPool()
