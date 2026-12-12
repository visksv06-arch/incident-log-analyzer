
import re
from collections import Counter


def analyze_logs(log_text):

    lines = [
        line.strip()
        for line in log_text.strip().splitlines()
        if line.strip()
    ]

    error_lines = [
        line for line in lines
        if re.search(
            r"ERROR|CRITICAL|FATAL|Exception|Traceback",
            line,
            re.IGNORECASE
        )
    ]

    # Remove timestamps to group repeated errors
    def clean_message(line):
        return re.sub(
            r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\s+",
            "",
            line
        )

    counts = Counter(clean_message(line) for line in error_lines)

    timeline = [
        {"message": message, "count": count}
        for message, count in counts.items()
    ]

    combined = " ".join(counts.keys()).lower()

    if "connection pool" in combined:
        cause = "Possible database connection pool exhaustion."
        suggestions = [
            "Check database connection pool usage.",
            "Inspect active database connections.",
            "Investigate slow database queries."
        ]

    elif "timeout" in combined:
        cause = "Possible service timeout."
        suggestions = [
            "Check service availability.",
            "Investigate network latency.",
            "Review timeout configurations."
        ]

    elif "memory" in combined:
        cause = "Possible memory resource issue."
        suggestions = [
            "Monitor memory consumption.",
            "Check application resource usage.",
            "Investigate possible memory leaks."
        ]

    elif error_lines:
        cause = "Application errors detected. Further investigation required."
        suggestions = [
            "Inspect the error messages.",
            "Check recent application changes.",
            "Review related service logs."
        ]

    else:
        cause = "No major errors detected."
        suggestions = ["Continue monitoring the application."]

    return {
        "total": len(lines),
        "error_count": len(error_lines),
        "timeline": timeline,
        "root_cause": cause,
        "suggestions": suggestions
    }
