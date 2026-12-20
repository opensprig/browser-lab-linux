"""Runs each lab against this machine: setup as root, every check must fail first, then the solution commands
(as student, or root for sudo steps) and every check must pass. Needs a 'student' user; run as root."""
import json, re, subprocess, sys
labs = json.load(open("/home/claude/browser-lab/labs/labs-2-6.json"))
def run(cmd, root=False):
    if root: return subprocess.run(["sh", "-c", cmd], cwd="/home/student", capture_output=True, text=True)
    return subprocess.run(["su", "-s", "/bin/bash", "student", "-c", f"cd ~ && {cmd}"], capture_output=True, text=True)
def check(c):
    t = c["type"]
    if t == "script": return run(c["script"], root=True).returncode == 0
    if t == "file_contains":
        try: text = open(c["path"]).read()
        except FileNotFoundError: return False
        return re.search(c["pattern"].replace("\\s", r"\s"), text, re.M | (re.I if c.get("ignore_case") else 0)) is not None
    if t == "file_exists":
        import os; return os.path.exists(c["path"])
    return None
bad = 0
for lab in labs:
    subprocess.run("rm -rf /home/student/* /home/student/.[!.]* /srv/team /srv/drop; userdel -r alice 2>/dev/null; userdel -r bob 2>/dev/null; groupdel team 2>/dev/null; true", shell=True)
    r = run(lab["setup"], root=True)
    if r.returncode: print("SETUP FAILED", lab["title"], r.stderr); bad += 1; continue
    tasks = [t for t in lab["tasks"] if t.get("kind") is None]
    for t in tasks:
        if check(t["check"]): print("  already passes before solving:", lab["title"], t["id"]); bad += 1
    for t in tasks:
        r = run(t["_solve"], root=t["_root"])
        if r.returncode: print("  solve failed:", t["id"], r.stderr.strip()[:200])
        ok = check(t["check"])
        if not ok: print("  CHECK FAILS after solving:", lab["title"], t["id"]); bad += 1
    print(f"{lab['title']}: {len(tasks)} hands-on steps tested")
print("PROBLEMS:", bad); sys.exit(1 if bad else 0)
