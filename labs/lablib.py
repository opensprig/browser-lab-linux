"""Helpers for writing browser labs (steps, checks and the commands that solve each step for test_labs.py)."""
import json

def task(id, title, details, check, solution, hint=None, expected=None, solve=None, root=False):
    t = {"id": id, "title": title, "details": details, "check": check, "solution": solution}
    if hint: t["hint"] = hint
    if expected: t["expected"] = expected
    t["_solve"] = solve if solve is not None else solution
    t["_root"] = root
    return t
def info(id, title, details): return {"id": id, "kind": "info", "title": title, "details": details, "check": {"type": "manual"}}
def q(id, title, details, options, answer, hint=None):
    t = {"id": id, "kind": "question", "title": title, "details": details, "options": options, "answer": answer, "check": {"type": "manual"}}
    if hint: t["hint"] = hint
    return t
def sh(script): return {"type": "script", "script": script}
H = "/home/student"

TIME_NOTE = "You have **30 minutes** on the machine and can add 15 minutes twice. When the time is over, or you close the page, the machine and its files are gone and a new machine starts fresh; your ticked steps are saved."

