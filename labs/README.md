# Browser lab content

The labs that run on this image in the learning portal. `build_labs.py` holds labs 2–6 (steps, setup scripts and
command checks) and writes `labs-2-6.json`; `test_labs.py` runs every lab on a Linux machine with a `student` user
(as root): each setup script, every check failing before the work, the solution commands, and every check passing
after. Run both after changing a lab, then update the lab in the portal (Admin → Labs).

Lab 1, "Linux Basics: Your First Hour in the Terminal", is `linux-basics.json`.
