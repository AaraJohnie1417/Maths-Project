from django.core.management.base import BaseCommand

from simulator.models import Choice, Scenario


DATA = [
    {
        "title": "Suspicious password reset email",
        "slug": "phishing-password-reset",
        "category": Scenario.Category.PHISHING,
        "order": 1,
        "situation": """From: security@paypa1-support.net
Subject: URGENT — Verify your account now

Dear user,
We detected unusual login activity. Click the link below within 1 hour or your account will be suspended:
http://paypa1-verify.example/reset

— PayPal Security Team""",
        "red_flags": "Misspelled domain (paypa1), pressure tactic, unsolicited link, generic greeting.",
        "choices": [
            {
                "label": "Click the link and enter your password to verify.",
                "is_correct": False,
                "explanation": "Never use links from unexpected emails to enter credentials. Open the official site directly by typing the URL or using a bookmark.",
            },
            {
                "label": "Ignore the email and log in to PayPal only via the official app or paypal.com.",
                "is_correct": True,
                "explanation": "Correct. Go to the real site or app yourself. Report phishing if the brand offers a reporting channel.",
            },
            {
                "label": "Reply with your full card number so they can verify you faster.",
                "is_correct": False,
                "explanation": "Legitimate companies never ask for full card details by email. This would expose you to fraud.",
            },
        ],
    },
    {
        "title": "Too-good job offer on WhatsApp",
        "slug": "scam-job-offer",
        "category": Scenario.Category.PHISHING,
        "order": 2,
        "situation": """Hi! We saw your profile. Earn ₹3,000/day working from phone. No skills needed.
Pay a small ₹499 registration fee to get started. Send fee to this UPI ID: quickjobs.pay@bank

Reply YES to begin.""",
        "red_flags": "Upfront payment, vague employer, unrealistic pay, unsolicited contact.",
        "choices": [
            {
                "label": "Pay the registration fee — it's small and the job sounds easy.",
                "is_correct": False,
                "explanation": "Upfront fees for vague jobs are a common scam. Real employers rarely ask for payment before any contract or verified hiring process.",
            },
            {
                "label": "Decline, block the number, and never pay unknown contacts for a 'job'.",
                "is_correct": True,
                "explanation": "Right. Research companies through official channels; never pay strangers for placement.",
            },
            {
                "label": "Share your Aadhaar and bank OTP so they can 'verify' you.",
                "is_correct": False,
                "explanation": "Never share OTPs or full ID details with strangers. That enables identity theft and emptying accounts.",
            },
        ],
    },
    {
        "title": "Bank SMS asking for OTP",
        "slug": "otp-request-sms",
        "category": Scenario.Category.PRIVACY,
        "order": 3,
        "situation": """SMS from unknown number:
\"Dear Customer, your bank account will be blocked. Share your OTP 485019 to confirm you are the real owner. Do not share with anyone else. -Bank Security\" """,
        "red_flags": "Bank will not ask for OTP by SMS; 'do not share' while asking for OTP is contradictory; unknown sender.",
        "choices": [
            {
                "label": "Send the OTP back in SMS so the account stays active.",
                "is_correct": False,
                "explanation": "Banks and RBI repeatedly warn: never share OTPs. Anyone with your OTP can authorize transactions.",
            },
            {
                "label": "Delete the message and call your bank using the number on your card or statement.",
                "is_correct": True,
                "explanation": "Correct. Use only official contact info. Report smishing if your bank supports it.",
            },
            {
                "label": "Forward the OTP to a friend to check if it's real.",
                "is_correct": False,
                "explanation": "Forwarding still exposes the OTP. Treat all OTP requests as sensitive and never share them.",
            },
        ],
    },
    {
        "title": "Free movie download page",
        "slug": "malicious-download-link",
        "category": Scenario.Category.PRIVACY,
        "order": 4,
        "situation": """You search for a new movie and land on a site that says:
\"HD download — allow notifications to unlock file\"
A popup asks to enable notifications and install a \"codec update\" .exe""",
        "red_flags": "Piracy sites, notification abuse, unexpected executable downloads.",
        "choices": [
            {
                "label": "Allow notifications and run the codec installer.",
                "is_correct": False,
                "explanation": "This pattern often delivers malware or adware. Use legal streaming services and avoid random executables.",
            },
            {
                "label": "Close the tab, don't install anything, and use a trusted legal service.",
                "is_correct": True,
                "explanation": "Safe choice. Keep your browser and OS updated; use reputable sources only.",
            },
            {
                "label": "Disable antivirus temporarily so the download completes faster.",
                "is_correct": False,
                "explanation": "Disabling security for unknown downloads is extremely risky and a common path to ransomware.",
            },
        ],
    },
    {
        "title": "Viral health headline",
        "slug": "misinformation-health-claim",
        "category": Scenario.Category.MISINFO,
        "order": 5,
        "situation": """A forwarded message claims:
\"BREAKING: Common kitchen spice cures diabetes in 48 hours — doctors hide this!\"
The message has no source link, only ALL CAPS and emojis.""",
        "red_flags": "Sensational cure claim, conspiracy framing, no credible source, emotional manipulation.",
        "choices": [
            {
                "label": "Forward it to family groups so they can try it quickly.",
                "is_correct": False,
                "explanation": "Spreading unverified health claims can harm people who skip real treatment. Check with medical professionals and credible sources first.",
            },
            {
                "label": "Don't forward; check reputable health organizations or your doctor before trusting cures.",
                "is_correct": True,
                "explanation": "Good digital citizenship: pause, verify with authoritative sources, and avoid amplifying misinformation.",
            },
            {
                "label": "Believe it if many people in the group already forwarded it.",
                "is_correct": False,
                "explanation": "Popularity does not equal truth (bandwagon fallacy). Evidence comes from studies and experts, not chain forwards.",
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Load sample DigitalSense scenarios (idempotent per slug)."

    def handle(self, *args, **options):
        created = 0
        for row in DATA:
            scenario, was_new = Scenario.objects.update_or_create(
                slug=row["slug"],
                defaults={
                    "title": row["title"],
                    "category": row["category"],
                    "situation": row["situation"],
                    "red_flags": row["red_flags"],
                    "order": row["order"],
                    "is_published": True,
                },
            )
            if was_new:
                created += 1
            scenario.choices.all().delete()
            for i, c in enumerate(row["choices"]):
                Choice.objects.create(
                    scenario=scenario,
                    label=c["label"],
                    is_correct=c["is_correct"],
                    explanation=c["explanation"],
                    order=i,
                )
            self.stdout.write(self.style.SUCCESS(f"Scenario: {scenario.slug}"))
        self.stdout.write(self.style.SUCCESS(f"Done. New scenarios: {created}, total processed: {len(DATA)}"))
