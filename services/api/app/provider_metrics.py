"""Provider instrumentation accepts only fixed operation names and outcome categories."""


class MeteredAI:
    CAPABILITIES = {
        "assess_writing": "writing",
        "assess_speaking": "speaking",
        "tutor": "tutor",
        "recognize": "recognition",
        "synthesize": "synthesis",
    }

    def __init__(self, provider, metrics):
        self.provider, self.metrics = provider, metrics

    def __getattr__(self, name):
        operation = getattr(self.provider, name)
        if name not in self.CAPABILITIES:
            return operation

        async def invoke(*args, **kwargs):
            try:
                result = await operation(*args, **kwargs)
            except Exception:
                self.metrics.record_provider(self.CAPABILITIES[name], "failure")
                raise
            outcome = "success"
            if (
                getattr(result, "usable", True) is False
                or getattr(result, "outcome", None) == "uncertain"
                or getattr(result, "validity", None) == "uncertain"
            ):
                outcome = "uncertain"
            self.metrics.record_provider(self.CAPABILITIES[name], outcome)
            return result

        return invoke
