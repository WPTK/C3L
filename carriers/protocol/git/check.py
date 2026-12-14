"""Write and read C3L-Score trailers and notes in a throwaway git repository."""

import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
from c3l_protocols import parse_trailer  # noqa: E402

failures = 0


def git(repo, *args, stdin=None):
    done = subprocess.run(["git", "-C", str(repo), "-c", "user.name=Example", "-c", "user.email=example@example.org",
                           "-c", "commit.gpgsign=false", *args],
                          input=stdin, capture_output=True, text=True, check=True)
    return done.stdout


def trailers(repo, text):
    return git(repo, "interpret-trailers", "--parse", stdin=text)


def score_from_git(repo, text):
    lines = [ln for ln in trailers(repo, text).splitlines() if ln.lower().startswith("c3l-score:")]
    if len(lines) != 1:
        return None
    try:
        return c3l.parse(lines[0].split(": ", 1)[1])
    except c3l.C3LError:
        return None


def expect(label, got, want):
    global failures
    if got != want:
        print(f"FAIL {label}: got {got!r}, want {want!r}")
        failures += 1


with tempfile.TemporaryDirectory() as tmp:
    repo = Path(tmp) / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "commit", "-q", "--allow-empty", "-m", "Review Example Work\n\nA short body.\n\nC3L-Score: 267/350")
    git(repo, "commit", "-q", "--allow-empty", "-m", "Mentions C3L-Score: 100/350 in prose only")
    git(repo, "commit", "-q", "--allow-empty", "-m", "Rate it later")
    git(repo, "notes", "--ref=c3l", "add", "-m", "C3L rating", "-m", "C3L-Score: 350/350", "HEAD")

    message = git(repo, "log", "-1", "--format=%B", "HEAD~2")
    expect("trailer via git", score_from_git(repo, message), 267)
    expect("trailer via standalone", parse_trailer(message), 267)
    note = git(repo, "notes", "--ref=c3l", "show", "HEAD")
    expect("note via git", score_from_git(repo, note), 350)
    expect("note via standalone", parse_trailer(note), 350)
    prose = git(repo, "log", "-1", "--format=%B", "HEAD~1")
    expect("prose mention via git", score_from_git(repo, prose), None)
    try:
        parse_trailer(prose)
        expect("prose mention via standalone", "accepted", "rejected")
    except c3l.C3LError:
        pass
    for bad in ("x\n\nC3L-Score: 351/350", "x\n\nC3L-Score: 267", "x\n\nC3L-Score: 1/350\nC3L-Score: 2/350"):
        expect(f"bad via git {bad!r}", score_from_git(repo, bad), None)
        try:
            parse_trailer(bad)
            expect(f"bad via standalone {bad!r}", "accepted", "rejected")
        except c3l.C3LError:
            pass
print(f"git: {failures} failures")
sys.exit(1 if failures else 0)
