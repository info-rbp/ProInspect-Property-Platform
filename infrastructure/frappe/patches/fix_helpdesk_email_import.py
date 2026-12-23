import sys
from pathlib import Path
import re

bench = Path(sys.argv[1]) if len(sys.argv) == 2 else Path("/home/frappe/frappe-bench")

helpdesk = (
    bench
    / "apps/helpdesk/studio/helpdesk/components/ticket"
    / "PortalEmailContent.vue"
)

utils = (
    bench
    / "apps/frappe/ui/src/components/ActivityTimeline"
    / "utils.ts"
)

email_css = utils.with_name("emailCss.ts")

if not helpdesk.is_file():
    raise SystemExit("Helpdesk component not found")

source = helpdesk.read_text()

pattern = re.compile(
    r'import\s*\{([^{}]*)\}\s*from\s*'
    r'(["\'])@framework/ui/components/'
    r'ActivityTimeline/utils\2\s*;?',
    re.S,
)

match = next(
    (
        m for m in pattern.finditer(source)
        if "applyCssToIframe" in m.group(1)
    ),
    None,
)

export_pattern = (
    r"\bexport\s+(?:async\s+)?"
    r"(?:function|const|let|var)\s+applyCssToIframe\b"
)

if match and re.search(export_pattern, utils.read_text()):
    print("Original export is available; no patch required")
    raise SystemExit(0)

if not email_css.is_file():
    raise SystemExit("Expected emailCss.ts module not found")

if not re.search(export_pattern, email_css.read_text()):
    raise SystemExit("Required function export not found")

correct = pattern.pattern.replace("Timeline/utils", "Timeline/emailCss")
already = [m for m in re.finditer(correct, source, re.S)
           if "applyCssToIframe" in m.group(1).replace(" ", "").strip().split(",")]
if match is None and len(already) == 1:
    print("Verified corrected email import")
    raise SystemExit(0)
if already or sum("applyCssToIframe" in m.group(1) for m in pattern.finditer(source)) != 1:
    raise SystemExit("Unexpected Helpdesk email imports; review upstream")

names = [
    item.strip()
    for item in match.group(1).split(",")
    if item.strip()
]

names.remove("applyCssToIframe")

replacement = ""

if names:
    replacement = (
        "import { " + ", ".join(names) + " } from "
        "'@framework/ui/components/ActivityTimeline/utils';\n"
    )

replacement += (
    "import { applyCssToIframe } from "
    "'@framework/ui/components/ActivityTimeline/emailCss';\n"
)

source = (
    source[:match.start()]
    + replacement
    + source[match.end():]
)

helpdesk.write_text(source)

print("SUCCESS: Helpdesk email import corrected")
