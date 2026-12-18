"""Track API usage estimates for awareness (not billing-accurate)."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class UsageTracker:
    calls: int = 0
    estimated_input_tokens: int = 0
    estimated_output_tokens: int = 0
    last_call_at: str | None = None
    errors: int = 0

    # Rough open-model vision estimate (image ~800–1500 tokens depending on size)
    TOKENS_PER_IMAGE = 1200
    TOKENS_PER_PROMPT_TEXT = 400
    TOKENS_PER_OUTPUT = 250

    def record_success(self, had_image: bool = True):
        self.calls += 1
        self.last_call_at = datetime.now().isoformat(timespec="seconds")
        self.estimated_input_tokens += self.TOKENS_PER_PROMPT_TEXT
        if had_image:
            self.estimated_input_tokens += self.TOKENS_PER_IMAGE
        self.estimated_output_tokens += self.TOKENS_PER_OUTPUT

    def record_error(self):
        self.errors += 1

    def summary(self) -> str:
        total = self.estimated_input_tokens + self.estimated_output_tokens
        return (
            f"Calls: {self.calls} | "
            f"Est. tokens: ~{total:,} "
            f"(in {self.estimated_input_tokens:,} / out {self.estimated_output_tokens:,}) | "
            f"Errors: {self.errors}"
        )

    def as_dict(self) -> dict:
        return {
            "calls": self.calls,
            "estimated_input_tokens": self.estimated_input_tokens,
            "estimated_output_tokens": self.estimated_output_tokens,
            "errors": self.errors,
            "last_call_at": self.last_call_at,
        }


# Global tracker used by the agent
tracker = UsageTracker()
