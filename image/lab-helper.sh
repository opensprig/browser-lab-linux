#!/bin/sh
# OpenSprig lab helper. Runs check and setup scripts sent by the learning portal over the machine's second serial
# port (ttyS1, started from /etc/inittab as root) and answers with the exit code and the first 4000 bytes of output.
#   portal -> machine:  RUN <id> <timeout seconds> <script, base64>\n
#   machine -> portal:  DONE <id> <exit code> <output, base64>\n
# Learners never see this port; their terminal is ttyS0.
stty raw -echo 2>/dev/null
echo "READY"
while IFS= read -r line; do
  set -f
  # shellcheck disable=SC2086
  set -- $line
  set +f
  [ "$1" = "RUN" ] && [ -n "$2" ] || continue
  id=$2; limit=${3:-20}; f=/run/lab-helper.$$.sh; out=/run/lab-helper.$$.out
  case "$limit" in ''|*[!0-9]*) limit=20 ;; esac
  if ! printf '%s' "$4" | base64 -d > "$f" 2>/dev/null; then echo "DONE $id 125 "; continue; fi
  (cd /home/student 2>/dev/null || cd /; HOME=/root timeout "$limit" sh "$f") > "$out" 2>&1 < /dev/null
  rc=$?
  echo "DONE $id $rc $(head -c 4000 "$out" | base64 -w0)"
  rm -f "$f" "$out"
done
