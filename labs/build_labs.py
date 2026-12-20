"""OpenSprig browser labs 2-6: steps, setup scripts and command checks, plus the commands that solve each step
(used only by test_labs.py to prove every check fails before and passes after)."""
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

labs = []

# ---------------------------------------------------------------- 2. Finding files
labs.append({
 "title": "Finding Files and Folders",
 "summary": "Find anything on a Linux system with find and wildcards: by name, type, size and age, then act on what you found. Runs in your browser.",
 "objectives": ["Search by name with find -name and -iname", "Find hidden files and folders", "Filter by type, size and age", "Run a command on every file found with -exec", "Match file names with wildcards (globbing)"],
 "prerequisites": ["Linux Basics: Your First Hour in the Terminal (or the same basics)"],
 "instructions": "Someone left years of files in a folder called **archive** in your home folder. Your job is to find things in it quickly with `find` and wildcards, and save what you find in a folder called **found**.\n\n" + TIME_NOTE,
 "setup": r"""set -e
d=/home/student/archive
rm -rf "$d" /home/student/found
mkdir -p "$d/.secret"
for y in 2024 2025 2026; do
  mkdir -p "$d/$y/reports" "$d/$y/photos" "$d/$y/notes"
  for m in 01 06 11; do echo "Report $y-$m" > "$d/$y/reports/report-$y-$m.txt"; done
done
printf 'IMG' > "$d/2025/photos/beach.jpg"
printf 'IMG' > "$d/2026/photos/city.JPG"
printf 'PNG' > "$d/2024/photos/logo.png"
echo "todo: renew passport" > "$d/2026/notes/todo.md"
echo "hidden treasure" > "$d/.secret/treasure.txt"
head -c 2000000 /dev/zero > "$d/2024/notes/big-backup.img"
echo "server=10.0.0.5" > "$d/2025/notes/app.conf"
echo "debug=true" > "$d/2026/notes/web.conf"
touch -d '2020-01-15' "$d/2024/reports/report-2024-01.txt"
chown -R student:student "$d"
""",
 "tasks": [
  info("intro", "How find works", "`find` walks through folders and lists everything that matches your tests:\n\n```\nfind WHERE TESTS\n```\n\nFor example `find ~/archive -name '*.txt'` lists every file ending in `.txt` under `~/archive`. Put patterns in **quotes**, so the shell passes them to `find` instead of expanding them itself.\n\nStart with `ls -R ~/archive | head -30` and `tree -a ~/archive` to see what is there. First make the folder for your answers: `mkdir ~/found`."),
  task("conf", "Find the configuration files",
       "Find every file under `~/archive` whose name ends in **.conf**, and save the list in `~/found/conf.txt`.",
       sh(r"""f=/home/student/found/conf.txt; grep -q 'notes/app.conf' "$f" && grep -q 'notes/web.conf' "$f" && [ "$(grep -c . "$f")" -eq 2 ]"""),
       "mkdir -p ~/found\nfind ~/archive -name '*.conf' > ~/found/conf.txt\ncat ~/found/conf.txt",
       hint="-name with a wildcard in quotes: '*.conf'", expected="conf.txt lists app.conf and web.conf"),
  q("iname-q", "Upper and lower case", "One photo is called `city.JPG`, in capital letters. Which test finds both `beach.jpg` and `city.JPG`?",
    ["-name '*.jpg'", "-iname '*.jpg'", "-type jpg", "-name '*.JPG'"], 1, hint="The i stands for ignore case."),
  task("jpg", "Find the JPEG photos, any case",
       "Find every `.jpg` photo under `~/archive`, whatever the case of the extension, and save the list in `~/found/jpg.txt`.",
       sh(r"""f=/home/student/found/jpg.txt; grep -q 'beach.jpg' "$f" && grep -q 'city.JPG' "$f" && [ "$(grep -c . "$f")" -eq 2 ]"""),
       "find ~/archive -iname '*.jpg' > ~/found/jpg.txt\ncat ~/found/jpg.txt", expected="jpg.txt lists beach.jpg and city.JPG"),
  task("hidden", "Find the hidden treasure",
       "Somewhere in `~/archive` there is a hidden folder (its name starts with a dot) with a file called **treasure.txt** in it. Find it and copy it to `~/found/treasure.txt`.\n\n`ls` hides dot files, but `ls -a` and `find` show them.",
       {"type": "file_contains", "path": f"{H}/found/treasure.txt", "pattern": "hidden treasure"},
       "find ~/archive -name treasure.txt\ncp ~/archive/.secret/treasure.txt ~/found/",
       hint="find ~/archive -name treasure.txt shows where it is."),
  task("big", "Find the big file",
       "One file is much bigger than the others. Find files under `~/archive` that are **bigger than 1 MB** and save the list in `~/found/big.txt`.",
       sh(r"""f=/home/student/found/big.txt; grep -q 'big-backup.img' "$f" && [ "$(grep -c . "$f")" -eq 1 ]"""),
       "find ~/archive -type f -size +1M > ~/found/big.txt\nls -lh $(cat ~/found/big.txt)", hint="-size +1M means more than 1 megabyte."),
  task("old", "Find files nobody touched for a year",
       "Find files under `~/archive` that were last changed **more than 365 days ago**, and save the list in `~/found/old.txt`.",
       sh(r"""f=/home/student/found/old.txt; grep -q 'report-2024-01.txt' "$f" && [ "$(grep -c . "$f")" -eq 1 ]"""),
       "find ~/archive -type f -mtime +365 > ~/found/old.txt\ncat ~/found/old.txt", hint="-mtime +365 means modified more than 365 days ago."),
  task("dirs", "Count folders by name",
       "How many **folders** called `notes` are there under `~/archive`? Count them with `find` and `wc -l`, and save just the number in `~/found/notes-count.txt`.",
       sh(r"""[ "$(tr -d ' \n' < /home/student/found/notes-count.txt)" = "3" ]"""),
       "find ~/archive -type d -name notes | wc -l > ~/found/notes-count.txt\ncat ~/found/notes-count.txt",
       hint="-type d finds only directories (folders)."),
  task("exec", "Copy every November report",
       "Copy every report from November (`report-*-11.txt`) into a new folder `~/found/november`, in one `find` command with `-exec`.\n\nIn `-exec`, `{}` stands for each file found, and the command ends with `\\;`.",
       sh(r"""d=/home/student/found/november; [ "$(ls "$d" | grep -c '^report-20..-11.txt$')" -eq 3 ] && [ "$(ls "$d" | wc -l)" -eq 3 ]"""),
       "mkdir -p ~/found/november\nfind ~/archive -name 'report-*-11.txt' -exec cp {} ~/found/november/ \\;\nls ~/found/november",
       solve="mkdir -p ~/found/november\nfind ~/archive -name 'report-*-11.txt' -exec cp {} ~/found/november/ \\;",
       expected="~/found/november has the three November reports"),
  q("glob", "Wildcards in the shell", "In `~/archive/2026/reports` there are `report-2026-01.txt`, `report-2026-06.txt` and `report-2026-11.txt`. Which pattern matches the first two but **not** the November one?\n\n(`*` matches anything, `?` exactly one character.)",
    ["report-2026-*.txt", "report-2026-0?.txt", "report-2026-1?.txt", "report-*.txt"], 1, hint="Try each with ls in that folder."),
  task("which", "Where does a command live?",
       "Commands are files too. Find out where the `find` command itself is, with `which`, and save the answer in `~/found/which.txt`.",
       {"type": "file_contains", "path": f"{H}/found/which.txt", "pattern": "/find\\s*$"},
       "which find > ~/found/which.txt\ncat ~/found/which.txt"),
  info("done", "Well done!", "You searched a messy folder by name, case, hidden files, size, age and type, and acted on what you found with `-exec`.\n\nUseful extras: `find / -name passwd 2>/dev/null` searches the whole system and hides the \"Permission denied\" messages, and `-delete` removes what you find (use it with care)."),
 ]})

# ---------------------------------------------------------------- 3. Viewing and searching text
access = []
ips = ["10.0.0.7","10.0.0.7","192.168.1.20","10.0.0.7","172.16.0.3","192.168.1.20","10.0.0.7","10.0.0.9","172.16.0.3","10.0.0.7",
       "192.168.1.20","10.0.0.9","10.0.0.7","172.16.0.3","10.0.0.7","192.168.1.20","10.0.0.9","10.0.0.7","172.16.0.3","10.0.0.7"]
paths = ["/","/courses","/login","/courses/rhcsa","/missing","/labs","/login","/admin","/courses","/old-page",
         "/","/labs","/login","/courses","/quizzes","/broken-link","/","/labs","/courses/rhcsa","/logout"]
methods = ["GET","GET","POST","GET","GET","GET","POST","GET","GET","GET","GET","GET","POST","GET","GET","GET","GET","GET","GET","POST"]
status = [200,200,200,200,404,200,401,403,200,404,200,200,200,200,200,404,200,500,200,200]
for i in range(20):
    access.append(f"{ips[i]} {methods[i]} {paths[i]} {status[i]}")
access_txt = "\n".join(access) + "\n"
auth_txt = "Dec 20 09:00:01 sshd: Accepted password for sara\nDec 20 09:05:12 sshd: ERROR invalid user admin\nDec 20 09:05:15 sshd: error: maximum authentication attempts\nDec 20 09:10:00 sudo: sara : COMMAND=/bin/ls\nDec 20 09:12:44 sshd: Error reading from socket\nDec 20 09:20:00 cron: job finished\n"
labs.append({
 "title": "Viewing and Searching Text",
 "summary": "Read and search log files like an administrator: head, tail, grep with its most useful options, wc, sort and uniq. Runs in your browser.",
 "objectives": ["Show the start and end of a file with head and tail", "Search with grep, including -i, -v and -c", "Count lines with wc -l", "Find the most common values with sort and uniq -c"],
 "prerequisites": ["Linux Basics: Your First Hour in the Terminal (or the same basics)"],
 "instructions": "A small web server left its logs in the **logs** folder in your home folder: `access.log` (one line per request: address, method, page, status code) and `auth.log` (sign-in messages). You will read them and answer questions with text tools, saving answers in a folder called **answers**.\n\n" + TIME_NOTE,
 "setup": "set -e\nmkdir -p /home/student/logs\nrm -rf /home/student/answers\ncat > /home/student/logs/access.log <<'EOF'\n" + access_txt + "EOF\ncat > /home/student/logs/auth.log <<'EOF'\n" + auth_txt + "EOF\nchown -R student:student /home/student/logs\n",
 "tasks": [
  info("intro", "Your log files", "Make the folder for your answers with `mkdir ~/answers`, then look at the logs: `cat ~/logs/access.log` and `less ~/logs/auth.log` (press **q** to leave `less`).\n\nEach line of `access.log` looks like `10.0.0.7 GET /courses 200`: who asked, how, for which page, and the answer code (200 = OK, 404 = not found, 500 = server error)."),
  task("head", "The first five requests", "Save the **first 5 lines** of `~/logs/access.log` in `~/answers/first5.txt`.",
       sh("head -n 5 /home/student/logs/access.log | cmp -s - /home/student/answers/first5.txt"),
       "mkdir -p ~/answers\nhead -n 5 ~/logs/access.log > ~/answers/first5.txt", hint="head -n NUMBER FILE"),
  task("tail", "The last three requests", "Save the **last 3 lines** of `~/logs/access.log` in `~/answers/last3.txt`.",
       sh("tail -n 3 /home/student/logs/access.log | cmp -s - /home/student/answers/last3.txt"),
       "tail -n 3 ~/logs/access.log > ~/answers/last3.txt", hint="tail works like head, from the end. tail -f FILE keeps following a growing log (Ctrl+C to stop)."),
  task("count", "How many requests?", "Count the lines of `~/logs/access.log` with `wc -l` and save **just the number** in `~/answers/count.txt`.\n\nTip: `wc -l < FILE` prints the number without the file name.",
       sh("[ \"$(tr -d ' \\n' < /home/student/answers/count.txt)\" = \"$(wc -l < /home/student/logs/access.log | tr -d ' ')\" ]"),
       "wc -l < ~/logs/access.log > ~/answers/count.txt\ncat ~/answers/count.txt"),
  task("notfound", "Pages that were not found", "Save every line of `access.log` with the status **404** in `~/answers/404.txt`.",
       sh("grep 404 /home/student/logs/access.log | cmp -s - /home/student/answers/404.txt"),
       "grep 404 ~/logs/access.log > ~/answers/404.txt\ncat ~/answers/404.txt", expected="404.txt has the 3 not-found requests"),
  task("posts", "Count the POST requests", "How many requests used **POST**? Count them with `grep -c` and save the number in `~/answers/posts.txt`.",
       sh("[ \"$(tr -d ' \\n' < /home/student/answers/posts.txt)\" = \"$(grep -c POST /home/student/logs/access.log)\" ]"),
       "grep -c POST ~/logs/access.log > ~/answers/posts.txt\ncat ~/answers/posts.txt", hint="-c counts matching lines instead of printing them."),
  task("errors", "Errors in any case", "`auth.log` writes ERROR, error and Error. Save every line that contains the word in **any case** in `~/answers/errors.txt`.",
       sh("grep -i error /home/student/logs/auth.log | cmp -s - /home/student/answers/errors.txt"),
       "grep -i error ~/logs/auth.log > ~/answers/errors.txt\ncat ~/answers/errors.txt", hint="-i ignores upper and lower case.", expected="errors.txt has 3 lines"),
  task("notok", "Everything that was not OK", "Save every request whose status is **not 200** in `~/answers/problems.txt`.",
       sh("grep -v 200 /home/student/logs/access.log | cmp -s - /home/student/answers/problems.txt"),
       "grep -v 200 ~/logs/access.log > ~/answers/problems.txt\ncat ~/answers/problems.txt", hint="-v shows the lines that do NOT match."),
  task("topip", "Who sent the most requests?",
       "Find the address that sent the most requests, and save the result line in `~/answers/top.txt`. Build it step by step:\n\n1. `cut -d' ' -f1 ~/logs/access.log` shows only the first column (the addresses).\n2. Add `| sort` to put equal addresses together.\n3. Add `| uniq -c` to count each one.\n4. Add `| sort -rn | head -n 1` to keep the biggest count.",
       {"type": "file_contains", "path": f"{H}/answers/top.txt", "pattern": "^\\s*9\\s+10\\.0\\.0\\.7\\s*$"},
       "cut -d' ' -f1 ~/logs/access.log | sort | uniq -c | sort -rn | head -n 1 > ~/answers/top.txt\ncat ~/answers/top.txt",
       expected="top.txt says 9 10.0.0.7"),
  q("uniq-q", "Why sort before uniq?", "Why do you need `sort` before `uniq -c`?",
    ["uniq only works on numbers", "uniq only joins equal lines that are next to each other", "sort removes duplicates first", "It is not needed; uniq sorts by itself"], 1),
  info("done", "Well done!", "You read logs with `head`, `tail` and `less`, searched them with `grep` (`-i`, `-v`, `-c`), counted with `wc -l`, and found the busiest address with `cut | sort | uniq -c | sort -rn`. That last pipeline is one of the most useful one-liners an administrator knows."),
 ]})

# ---------------------------------------------------------------- 4. Pipes and redirection
names = ["maria","ahmed","li","sara","ahmed","omar","anna","li","zoe","maria","adam","sara","noor","anna","ali"]
labs.append({
 "title": "Pipes and Redirection",
 "summary": "Connect commands like an expert: send output to files with > and >>, handle errors with 2> and 2>&1, and chain commands with pipes and tee. Runs in your browser.",
 "objectives": ["Write and append output to files with > and >>", "Send error messages to a file with 2>", "Capture output and errors together with 2>&1", "Chain commands with pipes", "Save and show output at once with tee"],
 "prerequisites": ["Viewing and Searching Text (or grep, sort and wc basics)"],
 "instructions": "Every command has three channels: **standard input** (what it reads), **standard output** (its results) and **standard error** (its error messages). In this lab you will point them at files and at other commands. Your data is in the **data** folder in your home folder; save results in a folder called **out**.\n\n" + TIME_NOTE,
 "setup": "set -e\nmkdir -p /home/student/data\nrm -rf /home/student/out\nprintf '%s\\n' " + " ".join(names) + " > /home/student/data/names.txt\nchown -R student:student /home/student/data\n",
 "tasks": [
  info("intro", "The three channels", "Try these and watch what happens:\n\n```\nls ~/data\nls ~/nothing-here\n```\n\nThe first prints a result (standard output), the second an error (standard error). Both appear on the screen, but they are different channels, and you can send each one somewhere else. Make the folder for your results: `mkdir ~/out`."),
  task("write", "Write, then append", "Create `~/out/note.txt` containing the line `first`, using `echo` and `>`. Then add a second line `second` **without** removing the first, using `>>`.",
       sh("printf 'first\\nsecond\\n' | cmp -s - /home/student/out/note.txt"),
       "mkdir -p ~/out\necho first > ~/out/note.txt\necho second >> ~/out/note.txt\ncat ~/out/note.txt",
       hint="> replaces the file, >> adds to the end.", expected="note.txt has exactly two lines: first, second"),
  q("over-q", "Careful with >", "What does `echo hello > ~/out/note.txt` do to a file that already has text in it?",
    ["Adds hello at the end", "Replaces everything in it with hello", "Refuses, because the file exists", "Adds hello at the start"], 1),
  task("stderr", "Catch an error message", "Run `ls ~/nothing-here` again, but send its **error message** into `~/out/errors.txt` instead of the screen.",
       {"type": "file_contains", "path": f"{H}/out/errors.txt", "pattern": "No such file"},
       "ls ~/nothing-here 2> ~/out/errors.txt\ncat ~/out/errors.txt", hint="2> redirects channel 2, standard error."),
  task("both", "Results and errors in one file", "Run `ls ~/data ~/nothing-here` so that **both** its result and its error go into `~/out/all.txt`.",
       sh("f=/home/student/out/all.txt; grep -q 'names.txt' \"$f\" && grep -q 'No such file' \"$f\""),
       "ls ~/data ~/nothing-here > ~/out/all.txt 2>&1\ncat ~/out/all.txt",
       hint="First > FILE, then 2>&1 sends errors to the same place as the output."),
  q("null-q", "Throwing output away", "Where do you send output you never want to see?",
    ["/dev/zero", "/tmp/trash", "/dev/null", "~/.trash"], 2, hint="It is a special file that swallows everything written to it."),
  task("unique", "Sorted names without duplicates", "`~/data/names.txt` has names in random order, some twice. Save the names **sorted and without duplicates** in `~/out/unique.txt`, using a pipe.",
       sh("sort -u /home/student/data/names.txt | cmp -s - /home/student/out/unique.txt"),
       "sort ~/data/names.txt | uniq > ~/out/unique.txt\ncat ~/out/unique.txt", hint="sort | uniq, or sort -u."),
  task("howmany", "How many different names?", "Count how many **different** names there are and save just the number in `~/out/howmany.txt`. Use a pipe of three commands.",
       sh("[ \"$(tr -d ' \\n' < /home/student/out/howmany.txt)\" = \"$(sort -u /home/student/data/names.txt | wc -l)\" ]"),
       "sort -u ~/data/names.txt | wc -l > ~/out/howmany.txt\ncat ~/out/howmany.txt"),
  task("anames", "Names that start with a", "Save the different names that **start with a** in `~/out/a-names.txt`, sorted. Chain `grep`, `sort` and `uniq` (or `sort -u`) with pipes.\n\nIn a grep pattern, `^` means \"the start of the line\".",
       sh("grep '^a' /home/student/data/names.txt | sort -u | cmp -s - /home/student/out/a-names.txt"),
       "grep '^a' ~/data/names.txt | sort -u > ~/out/a-names.txt\ncat ~/out/a-names.txt", expected="a-names.txt: adam, ahmed, ali, anna"),
  task("tee", "See it and save it", "`tee` writes what passes through it to a file **and** passes it on. Sort the names, save the full sorted list in `~/out/sorted.txt` with `tee`, and show only the first 3 on screen with `head`, all in one line.",
       sh("sort /home/student/data/names.txt | cmp -s - /home/student/out/sorted.txt"),
       "sort ~/data/names.txt | tee ~/out/sorted.txt | head -n 3"),
  info("done", "Well done!", "You used all three channels: `>` and `>>` for output, `2>` for errors, `> file 2>&1` for both, `/dev/null` to discard, and pipes with `tee` to connect commands. Almost every administrator one-liner is built from these pieces."),
 ]})

# ---------------------------------------------------------------- 5. Text processing
csv = "name,department,city,salary\nmaria,Sales,Riyadh,5200\nahmed,IT,Jeddah,7400\nsara,Sales,Dammam,4800\nli,IT,Riyadh,8100\nomar,HR,Riyadh,4300\nanna,Sales,Jeddah,5100\n"
conf = "# Web application settings\nport=8080\n# Turn off before going live\ndebug=true\nlog_level=info\n"
labs.append({
 "title": "Text Processing: cut, tr, sed and awk",
 "summary": "Change and extract text without opening an editor: cut columns, translate characters, edit files with sed and report on data with awk. Runs in your browser.",
 "objectives": ["Take columns out of a file with cut", "Change characters with tr", "Replace and delete lines with sed, also in place", "Filter rows and add up numbers with awk"],
 "prerequisites": ["Pipes and Redirection (or pipes and > basics)"],
 "instructions": "In the **data** folder in your home folder there is `employees.csv` (name, department, city, salary) and `app.conf`, a settings file. You will pull information out of them and change them with four classic text tools. Save results in a folder called **out**.\n\n" + TIME_NOTE,
 "setup": "set -e\nmkdir -p /home/student/data\nrm -rf /home/student/out\ncat > /home/student/data/employees.csv <<'EOF'\n" + csv + "EOF\ncat > /home/student/data/app.conf <<'EOF'\n" + conf + "EOF\nchown -R student:student /home/student/data\n",
 "tasks": [
  info("intro", "Your data", "Have a look first: `cat ~/data/employees.csv` and `cat ~/data/app.conf`, then make your results folder with `mkdir ~/out`.\n\nThe CSV file has a **header line** first, and its columns are separated by commas."),
  task("names", "Only the names", "Save only the **names** (first column) of the employees, **without the header line**, in `~/out/names.txt`.\n\n`tail -n +2` shows a file from line 2 on, and `cut -d, -f1` keeps column 1 of comma-separated lines.",
       sh("tail -n +2 /home/student/data/employees.csv | cut -d, -f1 | cmp -s - /home/student/out/names.txt"),
       "mkdir -p ~/out\ntail -n +2 ~/data/employees.csv | cut -d, -f1 > ~/out/names.txt\ncat ~/out/names.txt", hint="-d sets the separator, -f the field (column)."),
  task("upper", "Shout the cities", "Save the **cities** (third column, no header) in **capital letters** in `~/out/cities.txt`, with `cut` and `tr`.",
       sh("tail -n +2 /home/student/data/employees.csv | cut -d, -f3 | tr a-z A-Z | cmp -s - /home/student/out/cities.txt"),
       "tail -n +2 ~/data/employees.csv | cut -d, -f3 | tr a-z A-Z > ~/out/cities.txt\ncat ~/out/cities.txt", hint="tr a-z A-Z changes every lowercase letter to uppercase."),
  task("sed-s", "Turn off debug, in place", "Edit `~/data/app.conf` **in place** so that `debug=true` becomes `debug=false`, with `sed -i`. Don't open an editor.",
       sh("f=/home/student/data/app.conf; grep -qx 'debug=false' \"$f\" && ! grep -q 'debug=true' \"$f\" && grep -qx 'port=8080' \"$f\""),
       "sed -i 's/debug=true/debug=false/' ~/data/app.conf\ncat ~/data/app.conf", hint="sed 's/OLD/NEW/' replaces; -i changes the file itself.", expected="app.conf says debug=false; the rest is unchanged"),
  task("sed-d", "Settings without comments", "Save `app.conf` **without its comment lines** (lines starting with `#`) in `~/out/clean.conf`. Leave `app.conf` itself as it is.",
       sh("f=/home/student/out/clean.conf; ! grep -q '^#' \"$f\" && grep -q '^port=8080$' \"$f\" && grep -q '^log_level=info$' \"$f\" && [ \"$(grep -c . \"$f\")\" -eq 3 ]"),
       "sed '/^#/d' ~/data/app.conf > ~/out/clean.conf\ncat ~/out/clean.conf", hint="sed '/PATTERN/d' deletes matching lines."),
  q("awk-q", "Telling awk about commas", "In `awk -F, '{print $1}' file`, what does `-F,` do?",
    ["Prints the first line only", "Uses a comma as the column separator", "Forces awk to ignore errors", "Writes the output to a file"], 1),
  task("sales", "Who works in Sales?", "With `awk`, save the **name and city** of everyone in the **Sales** department in `~/out/sales.txt`, one person per line, separated by a space (for example `maria Riyadh`).",
       sh("awk -F, '$2==\"Sales\" {print $1, $3}' /home/student/data/employees.csv | cmp -s - /home/student/out/sales.txt"),
       "awk -F, '$2==\"Sales\" {print $1, $3}' ~/data/employees.csv > ~/out/sales.txt\ncat ~/out/sales.txt",
       hint="$2 is the second column; $2==\"Sales\" picks the rows.", expected="sales.txt: maria Riyadh, sara Dammam, anna Jeddah"),
  task("total", "Add up the salaries", "With `awk`, add up the **salary** column (skip the header) and save just the total in `~/out/total.txt`.\n\n`NR>1` skips the first line, `{sum += $4}` adds column 4, and `END {print sum}` prints the result at the end.",
       sh("[ \"$(tr -d ' \\n' < /home/student/out/total.txt)\" = 34900 ]"),
       "awk -F, 'NR>1 {sum += $4} END {print sum}' ~/data/employees.csv > ~/out/total.txt\ncat ~/out/total.txt", expected="total.txt says 34900"),
  task("riyadh", "Count people per city", "Count how many people live in each city and save the result, **sorted by city**, in `~/out/per-city.txt`. Combine what you know: `cut`, `sort` and `uniq -c` (skip the header).",
       sh("tail -n +2 /home/student/data/employees.csv | cut -d, -f3 | sort | uniq -c | cmp -s - /home/student/out/per-city.txt"),
       "tail -n +2 ~/data/employees.csv | cut -d, -f3 | sort | uniq -c > ~/out/per-city.txt\ncat ~/out/per-city.txt"),
  info("done", "Well done!", "You cut columns, translated characters, edited a file in place with `sed`, and reported on data with `awk`. On real servers these tools change hundreds of settings files or log lines in one command, which is why administrators love them."),
 ]})

# ---------------------------------------------------------------- 6. Permissions in depth
labs.append({
 "title": "Permissions in Depth",
 "summary": "Go beyond chmod 755: symbolic and numeric modes, execute rights, umask, group ownership and the setgid and sticky bits for shared folders. Runs in your browser.",
 "objectives": ["Change permissions with symbolic (u+x) and numeric (640) modes", "Make a script executable and run it", "Control default permissions with umask", "Give files to a group with chgrp", "Build shared folders with the setgid and sticky bits"],
 "prerequisites": ["Linux Basics: Your First Hour in the Terminal (users, groups and chmod)"],
 "instructions": "Your team needs files with exactly the right permissions. In the **perm** folder in your home folder there is a script and a report. The users **alice** and **bob** and the group **team** already exist on this machine. Commands that change things outside your home folder need `sudo` (password **student**).\n\n" + TIME_NOTE,
 "setup": r"""set -e
id alice >/dev/null 2>&1 || useradd -m alice
id bob >/dev/null 2>&1 || useradd -m bob
grep -q '^team:' /etc/group || groupadd team
usermod -aG team alice
usermod -aG team student
mkdir -p /home/student/perm
printf '#!/bin/sh\necho "It works!"\n' > /home/student/perm/hello.sh
echo "Quarterly report" > /home/student/perm/report.txt
chmod 644 /home/student/perm/hello.sh /home/student/perm/report.txt
chown -R student:student /home/student/perm
rm -rf /srv/drop /srv/team
""",
 "tasks": [
  info("intro", "Reading permissions again", "Run `ls -l ~/perm`. Remember the three sets **owner, group, others**, each with **r** (4), **w** (2) and **x** (1).\n\n`chmod` understands two ways of writing them:\n- **symbolic**: `u+x` (add execute for the owner), `g-w` (remove write for the group), `o=` (others get nothing);\n- **numeric**: `640` = owner rw-, group r--, others ---.\n\n`stat -c '%a %A %U %G %n' FILE` shows the number, the letters, the owner and the group."),
  task("exec", "Make the script runnable", "Try `~/perm/hello.sh`: it fails with \"Permission denied\". Give **only the owner** execute permission with a **symbolic** mode, then run it.",
       sh("f=/home/student/perm/hello.sh; [ \"$(stat -c %a \"$f\")\" = 744 ]"),
       "chmod u+x ~/perm/hello.sh\nls -l ~/perm/hello.sh\n~/perm/hello.sh", expected="ls -l shows -rwxr--r--, and the script prints It works!"),
  task("num", "Owner writes, group reads, others nothing", "Set `~/perm/report.txt` to **owner read and write, group read, others nothing**, with a **numeric** mode.",
       sh("[ \"$(stat -c %a /home/student/perm/report.txt)\" = 640 ]"),
       "chmod 640 ~/perm/report.txt\nls -l ~/perm/report.txt", hint="rw- = 6, r-- = 4, --- = 0."),
  task("group", "Give the report to the team", "Make the group **team** the group owner of `~/perm/report.txt`, so team members can read it, with `chgrp`.\n\nYou were added to team after you logged in, so your shell doesn't have the group yet (`id` shows it, `groups` in this shell may not). Use `sudo` for this one.",
       sh("[ \"$(stat -c %G /home/student/perm/report.txt)\" = team ]"),
       "sudo chgrp team ~/perm/report.txt\nls -l ~/perm/report.txt", root=True, solve="chgrp team /home/student/perm/report.txt", hint="chgrp GROUP FILE", expected="ls -l shows the group team"),
  q("umask-q", "What umask does", "New files start from 666 (rw-rw-rw-) and the **umask** takes permissions away. With `umask 027`, what permissions does a new file get?",
    ["750", "640", "027", "666"], 1, hint="666 minus 027, digit by digit: 6-0, 6-2, 6-7 (cannot go below 0)."),
  task("umask", "A private-by-default file", "Set your umask so new files are readable and writable **only by you**, then create `~/perm/private.txt` with `touch`. The umask lasts only in this shell.",
       sh("[ \"$(stat -c %a /home/student/perm/private.txt)\" = 600 ]"),
       "umask 077\ntouch ~/perm/private.txt\nls -l ~/perm/private.txt\numask", expected="private.txt is -rw-------"),
  task("shared", "A team folder that keeps the group", "Create **/srv/team** owned by user root and group **team**, with permissions **2770**: owner and group full access, others nothing, and the **setgid** bit (the leading 2), so new files inside belong to the team group.\n\nTry it: `sudo touch /srv/team/test.txt` and `sudo ls -l /srv/team` show that the new file belongs to the group team, not root.",
       sh("d=/srv/team; [ \"$(stat -c '%a %U %G' \"$d\")\" = \"2770 root team\" ]"),
       "sudo mkdir /srv/team\nsudo chgrp team /srv/team\nsudo chmod 2770 /srv/team\nls -ld /srv/team", root=True,
       solve="mkdir /srv/team\nchgrp team /srv/team\nchmod 2770 /srv/team",
       expected="ls -ld shows drwxrws--- root team"),
  task("sticky", "A drop folder where nobody deletes others' files", "Create **/srv/drop** where **everyone** can create files, but people can only delete **their own** files. That is permission **1777**: rwx for all, plus the **sticky** bit (the leading 1). Check it with `ls -ld /srv/drop`: the last letter is a `t`.",
       sh("d=/srv/drop; [ -k \"$d\" ] && [ \"$(stat -c %A \"$d\" | cut -c2-4)\" = rwx ] && [ \"$(stat -c %A \"$d\" | cut -c8-10)\" = rwt ]"),
       "sudo mkdir /srv/drop\nsudo chmod 1777 /srv/drop\nls -ld /srv/drop", root=True,
       solve="mkdir /srv/drop\nchmod 1777 /srv/drop",
       hint="/tmp works this way: try ls -ld /tmp.", expected="ls -ld ends in rwt"),
  q("bits-q", "Which special bit?", "You want every new file in a project folder to belong to the folder's group automatically. Which bit do you set on the folder?",
    ["The sticky bit (chmod +t)", "The setgid bit (chmod g+s)", "The execute bit (chmod +x)", "The setuid bit (chmod u+s)"], 1),
  info("done", "Well done!", "You used symbolic and numeric modes, made a script executable, set a umask, gave a file to a group, and built two kinds of shared folder: **setgid** (2770) so files keep the group, and **sticky** (1777) so people delete only their own files.\n\nOn RHCSA systems you will also meet **ACLs** (`setfacl`, `getfacl`) for permissions per user; this browser machine's filesystem does not support them, so practise those on your lab VMs."),
 ]})

out = []
for l in labs:
    out.append(l)
json.dump(out, open("/home/claude/browser-lab/labs/labs-2-6.json", "w"), indent=1)
print(len(out), [len(l["tasks"]) for l in out])
