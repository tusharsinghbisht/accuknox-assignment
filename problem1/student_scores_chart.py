"""
Task 2 - Data Processing and Visualization

Fetch students' test scores from an API, calculate the average score,
and draw a bar chart.

Assumption: the problem does not name a real API, and there is no stable public
API for student scores. So this script:
  * accepts any URL with --url that returns JSON in the format below, OR
  * by default starts a tiny local mock API (Python's built-in http.server)
    that serves data/students.json, and fetches from it over real HTTP.

Expected JSON format:
    [{"name": "Asha", "score": 88}, {"name": "Rohan", "score": 72}, ...]

Usage:
    python student_scores_chart.py                       # uses local mock API
    python student_scores_chart.py --url https://.../scores
    python student_scores_chart.py --show                # also open a window
"""

import argparse
import functools
import sys
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # render to file; works without a display
import matplotlib.pyplot as plt  # noqa: E402
import requests  # noqa: E402

DATA_DIR = Path(__file__).parent / "data"
OUTPUT_FILE = Path(__file__).parent / "output" / "student_scores.png"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):  # keep console output clean
        pass


def start_mock_api():
    """Serve the data/ folder on a free localhost port. Returns (server, base_url)."""
    handler = functools.partial(QuietHandler, directory=str(DATA_DIR))
    server = HTTPServer(("127.0.0.1", 0), handler)  # port 0 = pick any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    host, port = server.server_address
    return server, f"http://{host}:{port}"


def fetch_scores(url):
    """Fetch and validate the scores list."""
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    students = []
    for item in data:
        try:
            name = str(item["name"]).strip()
            score = float(item["score"])
        except (KeyError, TypeError, ValueError):
            print(f"Skipping invalid record: {item}", file=sys.stderr)
            continue
        if not 0 <= score <= 100:
            print(f"Skipping out-of-range score: {item}", file=sys.stderr)
            continue
        students.append({"name": name, "score": score})
    return students


def calculate_average(students):
    if not students:
        raise ValueError("No valid student scores to average")
    return sum(s["score"] for s in students) / len(students)


def plot_scores(students, average, output_file):
    names = [s["name"] for s in students]
    scores = [s["score"] for s in students]
    # Highlight students below the class average
    colors = ["#2a78d6" if s >= average else "#e3803b" for s in scores]

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(names, scores, color=colors)
    ax.axhline(average, color="#444", linestyle="--", linewidth=1, label=f"Class average: {average:.1f}")
    ax.bar_label(bars, fmt="%.0f", padding=2, fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.12), frameon=False)

    ax.set_title("Student Test Scores")
    ax.set_xlabel("Student")
    ax.set_ylabel("Score")
    ax.set_ylim(0, 105)
    ax.spines[["top", "right"]].set_visible(False)
    plt.xticks(rotation=45, ha="right")
    fig.tight_layout()

    output_file.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_file, dpi=120)
    return fig


def main():
    parser = argparse.ArgumentParser(description="Fetch student scores and plot them")
    parser.add_argument("--url", help="scores API URL (default: built-in mock API)")
    parser.add_argument("--show", action="store_true", help="open the chart in a window")
    args = parser.parse_args()

    server = None
    url = args.url
    if not url:
        server, base = start_mock_api()
        url = f"{base}/students.json"
        print(f"Using local mock API at {url}")

    try:
        students = fetch_scores(url)
        average = calculate_average(students)
    except (requests.RequestException, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    finally:
        if server:
            server.shutdown()

    print(f"Students: {len(students)}")
    print(f"Average score: {average:.2f}")
    print(f"Highest: {max(students, key=lambda s: s['score'])}")
    print(f"Lowest:  {min(students, key=lambda s: s['score'])}")

    plot_scores(students, average, OUTPUT_FILE)
    print(f"Chart saved to {OUTPUT_FILE}")

    if args.show:
        matplotlib.use("TkAgg", force=True)
        plt.show()
    return 0


if __name__ == "__main__":
    sys.exit(main())
