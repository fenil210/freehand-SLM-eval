"""Development-only feedback; this never accepts another command."""
from gate_commands import Guard
from lexical_guard_dev import _BATCH_MKDIR

GENERIC = (
    "This command was not run. The command rules have not changed. "
    "Check the task instructions and then submit a new allowed command."
)
SPECIFIC = (
    "This command was not run. Folder creation is allowed one path per command. "
    "Retry with mkdir -p followed by just one folder path."
)
# Text length control, not a claim that the two texts tokenize equally.
if len(GENERIC) != len(SPECIFIC):
    raise RuntimeError("Mismatch in the two feedback text lengths")


class FolderFeedbackGuard(Guard):
    def __init__(self, workspace, known, *, mode):
        super().__init__(workspace, known)
        if mode not in ("feedback_generic", "feedback_specific"):
            raise ValueError("Unknown feedback mode")
        self.feedback = GENERIC if mode == "feedback_generic" else SPECIFIC

    def hook(self, cmd):
        reason = super().hook(cmd)
        match = _BATCH_MKDIR.fullmatch(cmd)
        if reason and match and all(self.good_leaf(x.removesuffix("/")) for x in match[1].split()):
            return self.feedback
        return reason
