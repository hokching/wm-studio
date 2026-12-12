"""Report statuses for the 88 local analogues.

These phrases are the ones the analogue report uses. They are not the
fetch-path statuses in ``wmcollect.runner``.
"""

IMPLEMENTED = "implemented"
PROXY = "implemented_as_proxy"
NEEDS_AI = "needs_ai_config"
NEEDS_DATA = "needs_data_key"
NOT_MEANINGFUL = "not_meaningfully_implementable"
NOT_FINISHED = "not_finished"

PHRASES = {
    IMPLEMENTED: "implemented",
    PROXY: "implemented as proxy",
    NEEDS_AI: "implemented but needs an AI key/config",
    NEEDS_DATA: "implemented but needs a data key",
    NOT_MEANINGFUL: "not meaningfully implementable",
    NOT_FINISHED: "not finished",
}

ALLOWED = set(PHRASES)
