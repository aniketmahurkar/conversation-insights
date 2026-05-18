#!/usr/bin/env python3
"""Demo: runs the pipeline on multi-industry conversations.

Uses sample conversations inspired by the Bitext Customer Support dataset
(https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset)
which covers e-commerce, telecom, SaaS, fintech, and more.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.main_job import run_pipeline

# Multi-industry sample conversations (public domain patterns)
SAMPLE_CONVERSATIONS = [
    # --- E-commerce ---
    {
        "id": "ecom_001",
        "industry": "e-commerce",
        "channel": "chat",
        "text": (
            "Customer: I ordered a laptop 10 days ago and it still hasn't arrived. "
            "The tracking says 'label created' since day 2. This is unacceptable.\n"
            "Agent: I apologize for the delay. Let me check with our shipping partner. "
            "It looks like the package was lost in transit. I can either send a replacement "
            "with expedited shipping or issue a full refund.\n"
            "Customer: Send a replacement please. But I need it by Friday for work.\n"
            "Agent: Done — replacement shipped via overnight delivery. You'll receive "
            "tracking within 2 hours. I've also added a $20 credit to your account "
            "for the inconvenience."
        ),
    },
    # --- Telecom ---
    {
        "id": "telco_001",
        "industry": "telecom",
        "channel": "phone",
        "text": (
            "Customer: My internet has been dropping every 30 minutes for the past week. "
            "I work from home and this is costing me money. I've already restarted the "
            "router multiple times.\n"
            "Agent: I can see intermittent signal drops on your line. There's a known "
            "issue with the node serving your area — maintenance is scheduled for tomorrow. "
            "In the meantime, I can provision a temporary 5G hotspot at no charge.\n"
            "Customer: A week of outages and you're just now fixing it? I'm paying for "
            "500 Mbps and getting nothing. I want a credit for this month.\n"
            "Agent: Absolutely. I've applied a full month credit to your next bill. "
            "The hotspot will arrive today via courier."
        ),
    },
    # --- SaaS ---
    {
        "id": "saas_001",
        "industry": "saas",
        "channel": "email",
        "text": (
            "Customer: We upgraded to the Enterprise plan last week but our API rate "
            "limits haven't changed. We're still getting 429 errors at 100 req/s. "
            "The docs say Enterprise gets 1000 req/s.\n"
            "Agent: Thank you for flagging this. I can see your account was upgraded "
            "in our billing system but the rate limit configuration wasn't propagated "
            "to the API gateway. This is a known sync issue we're fixing. I've manually "
            "updated your limits — they should take effect within 5 minutes.\n"
            "Customer: Thanks. Can you also confirm our webhook endpoints are on the "
            "Enterprise SLA? We need the 99.99% guarantee for our production system."
        ),
    },
    # --- Fintech ---
    {
        "id": "fin_001",
        "industry": "fintech",
        "channel": "chat",
        "text": (
            "Customer: I see two identical charges of $49.99 on my statement from "
            "yesterday. I only made one purchase. Please reverse the duplicate.\n"
            "Agent: I can see the duplicate charge. This happened due to a timeout "
            "during payment processing — the first attempt appeared to fail but "
            "actually went through. I've initiated a reversal for the duplicate. "
            "It will appear on your statement within 3-5 business days.\n"
            "Customer: This is the second time this has happened. Is there a fix "
            "coming or should I switch to a different payment method?\n"
            "Agent: Our engineering team deployed a fix for the timeout handling "
            "last week. The duplicate you saw was from before that fix. It shouldn't "
            "recur, but I've flagged your account for monitoring."
        ),
    },
    # --- Healthcare/Wellness ---
    {
        "id": "health_001",
        "industry": "health-tech",
        "channel": "chat",
        "text": (
            "Customer: I can't sync my fitness tracker with the app anymore. "
            "It was working fine until the last app update. Now it just says "
            "'device not found' even though Bluetooth is on.\n"
            "Agent: The v4.2 update changed how we handle Bluetooth LE connections. "
            "Please try: Settings > Connected Devices > Forget Device, then re-pair. "
            "If that doesn't work, there's a hotfix in v4.2.1 rolling out today.\n"
            "Customer: The forget and re-pair worked! But I lost my last 3 days of "
            "sleep data. Is that recoverable?\n"
            "Agent: Your data is stored on the device for 7 days. Once synced, "
            "it should backfill automatically. Give it about 10 minutes."
        ),
    },
    # --- Travel ---
    {
        "id": "travel_001",
        "industry": "travel",
        "channel": "phone",
        "text": (
            "Customer: I need to cancel my flight booking for next Tuesday. "
            "My plans changed and I can't travel anymore.\n"
            "Agent: I can help with that. Your fare class allows free cancellation "
            "up to 24 hours before departure. Since your flight is 5 days out, "
            "you'll receive a full refund to your original payment method.\n"
            "Customer: How long will the refund take?\n"
            "Agent: Refunds typically process within 7-10 business days. "
            "I've cancelled the booking and you'll receive a confirmation email shortly."
        ),
    },
]


def main():
    print("=== Conversation Insights Pipeline — Multi-Industry Demo ===\n")
    print(f"Processing {len(SAMPLE_CONVERSATIONS)} conversations across "
          f"{len(set(c['industry'] for c in SAMPLE_CONVERSATIONS))} industries...\n")

    results = run_pipeline(
        records=SAMPLE_CONVERSATIONS,
        text_field="text",
        config_dir="config",
        output_dir="output",
    )

    print(f"\nResults written to output/results.json")
    print(f"Usage log written to output/usage_summary.json\n")

    # Print summary
    print(f"{'ID':<12} {'Industry':<12} {'Topic':<28} {'Sentiment':<10} {'Resolution'}")
    print("-" * 80)
    for r in results:
        print(f"{r['id']:<12} {r.get('industry',''):<12} "
              f"{r.get('primary_topic', 'N/A'):<28} "
              f"{r.get('sentiment', 'N/A'):<10} "
              f"{r.get('resolution_status', 'N/A')}")


if __name__ == "__main__":
    main()
