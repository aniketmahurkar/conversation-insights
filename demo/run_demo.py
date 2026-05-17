#!/usr/bin/env python3
"""Demo: runs the pipeline on synthetic conversations (fallback mode, no API key needed)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.main_job import run_pipeline

SAMPLE_CONVERSATIONS = [
    {
        "id": "conv_001",
        "channel": "chat",
        "customer_segment": "premium",
        "text": (
            "Customer: Hi, I can't log in to my account. I've tried resetting my password "
            "three times and it still doesn't work. This is really frustrating.\n"
            "Agent: I'm sorry to hear that. Let me look into your account. I can see there's "
            "a security lock on your account due to multiple failed attempts. I'll remove the "
            "lock now and send you a fresh reset link.\n"
            "Customer: Ok thanks, that worked. But why wasn't there any message telling me "
            "the account was locked? I wasted 30 minutes on this.\n"
            "Agent: You're right, that's a gap in our error messaging. I'll flag this to our "
            "product team. Is there anything else I can help with?\n"
            "Customer: No that's all. Thanks for fixing it quickly at least."
        ),
    },
    {
        "id": "conv_002",
        "channel": "phone",
        "customer_segment": "standard",
        "text": (
            "Customer: I need to cancel my subscription. I've been charged twice this month "
            "and nobody has helped me resolve it.\n"
            "Agent: I apologize for the inconvenience. Let me pull up your billing history. "
            "I can see the duplicate charge from May 3rd. I'll process a refund immediately "
            "and ensure this doesn't happen again.\n"
            "Customer: I still want to cancel. This isn't the first time I've had billing "
            "issues. Last month I was charged for a feature I never signed up for.\n"
            "Agent: I understand your frustration. The refund will appear in 3-5 business days. "
            "Regarding cancellation, I can process that now. Would you like me to proceed?\n"
            "Customer: Yes, please cancel it."
        ),
    },
    {
        "id": "conv_003",
        "channel": "chat",
        "customer_segment": "enterprise",
        "text": (
            "Customer: Our API integration stopped working after your last update. "
            "We're getting 500 errors on the /v2/transactions endpoint. This is blocking "
            "our month-end close.\n"
            "Agent: I see the issue. Our v2.3 release changed the authentication header format. "
            "You'll need to update from Bearer token to OAuth2. Here's the migration guide: "
            "docs.example.com/v2-migration.\n"
            "Customer: Why wasn't this communicated before the release? We have SLA requirements.\n"
            "Agent: You're right, this should have been in the changelog and communicated via email. "
            "I'm escalating this to our API team. In the meantime, you can use the v2.2 endpoint "
            "which is still active for 30 days.\n"
            "Customer: Fine, we'll use the fallback. But we need a proper deprecation policy going forward."
        ),
    },
]


def main():
    print("=== Conversation Insights Pipeline Demo ===\n")
    print(f"Processing {len(SAMPLE_CONVERSATIONS)} conversations...\n")

    results = run_pipeline(
        records=SAMPLE_CONVERSATIONS,
        text_field="text",
        config_dir="config",
        output_dir="output",
    )

    print(f"\nResults written to output/results.json")
    print(f"Usage log written to output/usage_summary.json\n")

    # Print summary
    for r in results:
        print(f"  [{r['id']}] {r.get('primary_topic', 'N/A')} | "
              f"Sentiment: {r.get('sentiment', 'N/A')} | "
              f"Resolution: {r.get('resolution_status', 'N/A')}")


if __name__ == "__main__":
    main()
