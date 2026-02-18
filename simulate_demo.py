import requests
import json
import time

URL_DEMO = "http://127.0.0.1:8000/demo-transcript"

def send_demo_test(label, transcript_text):
    payload = {
        "transcript_text": transcript_text
    }
    print(f"\n--- Testing: {label} ---")
    print(f"Transcript Snippet: {transcript_text[:100]}...")
    response = requests.post(URL_DEMO, json=payload)
    print(f"Status: {response.status_code}")
    print(f"Summary Analysis: {response.json().get('analysis', 'N/A')}")
    print(f"Triggered OpenClaw: {response.json().get('processed', False)}")

# REALISTIC DUMMY CONVERSATION
DUMMY_CONVO = """
Founder: Hey David! Great to catch you. I saw your talk on stage earlier - that vision for autonomous supply chains is brilliant.
Customer: Oh, thanks man! I appreciate it. It's been a hectic morning, I'm just looking for a decent cup of coffee now.
Founder: (Laughs) I feel you. The line at the main stand is insane. There's a smaller cart near the back entrance that's usually empty.
Customer: Good to know. By the way, how's your family? Are you still living in the valley?
Founder: Yeah, still there. Kids are growing up way too fast. We actually just got back from a trip to Japan.
Customer: Japan is incredible. I've been meaning to go for the snowboarding season.

[TRANSITION: The conversation shifts to business.]

Founder: Anyway, I've been meaning to ask—I saw Flux AI just hit a major milestone on LinkedIn. Are you guys preparing for the next round?
Customer: funny you mention it. We actually just closed our Seed+ last Thursday. $3.5M led by GV. We haven't officially announced it yet, but it's finalized.
Founder: That is huge! Congratulations. GV is a great partner to have.
Customer: Thanks. We're actually looking for some specific industry partners for our pilot launch in April.
Founder: That sounds perfect for us. David, I'm going to do some deep research on your recent funding and your April pilot requirements. I'll add you and Flux AI to my 'Strategic Partners' sheet in Google Sheets right now. I'll also draft a follow-up email so we can sync up with my head of operations early next week.
Customer: Sounds great. I'd love that. Check out our latest whitepaper if you can, it's on our site.
Founder: Will do. I'll have the research summarized and the invite in your inbox shortly. Catch you later!
"""

# Run the realistic demo test
send_demo_test("Realistic Founder-Customer Meeting", DUMMY_CONVO)
