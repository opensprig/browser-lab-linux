# OpenSprig browser lab image

The Linux machine that boots in the learner's browser in OpenSprig "Linux in the browser" labs
(learning.opensprig.com), run by [v86](https://github.com/copy/v86) (BSD-2-Clause).

- **What it is:** Alpine Linux 3.20 (32-bit x86) with bash, coreutils, shadow (`useradd`, `usermod`), sudo, nano, vim,
  less, grep/sed/awk, man pages, procps, ACL tools. User `student` (password `student`, sudo allowed) is logged in
  on the lab terminal. Starter files for the labs are in `image/home/` (they end up in `/home/student`).
- **Not possible in a browser machine:** systemd, SELinux, real networking, containers. Those labs run on the
  learner's own VMs with the OpenSprig lab kit.
- **Build and publish:** every push to `main` runs `build.sh` in GitHub Actions and publishes the result to GitHub
  Pages: `https://opensprig.github.io/browser-lab-linux/alpine/` (`rootfs.json`, `rootfs-flat/`, `seabios.bin`,
  `vgabios.bin`, `version.json`). The learning portal's environment "Linux in the browser" points there.
- **Keep v86 in step:** `V86_REF` in `build.sh` must match the v86 engine version bundled in the learning portal
  (`package.json` → `v86`).
- **Change the image:** edit `image/Dockerfile` or the files in `image/home/`, push, wait for the action. Learners get
  the new image the next time they open a lab; recorded lab progress is not affected.
- **Fast start:** after building the image, the action boots it once in v86 under Node (`make-state.mjs`), waits for
  the shell prompt and saves the machine as `state-128m-<hash>.bin.zst` (zstd) and writes `state.json` naming that file and its
  memory size. The portal (environment setting "Fast-start file" = `state.json`) reads `state.json` fresh each time,
  restores the named file only when the memory matches, so labs reach the prompt in seconds, then sets the machine's clock with `sudo -n /bin/date -s`
  (allowed without a password by `/etc/sudoers.d/zz-clock`; sudo uses the last matching rule, so it must sort after `student`). The file is made for 128 MB of memory: change the
  environment's memory and this file together. If the step fails the image is still published and labs boot normally.
- **Lab helper:** `/usr/local/sbin/lab-helper` (from `image/lab-helper.sh`) runs as root on the second serial port
  (ttyS1, from `/etc/inittab`). The portal sends `RUN <id> <seconds> <base64 script>` and gets
  `DONE <id> <exit code> <base64 output>` back; this powers command checks and per-lab setup scripts. Learners'
  terminal is ttyS0 and never sees it. The build checks the helper answers (as root) before saving the machine, and
  the portal enables the second port (`uart1`) so the saved machine restores.
- **Second terminal:** `ttyS2` has its own automatic login as `student` (from `/etc/inittab`); the portal shows it as
  Terminal 2 (`uart2`). The saved machine is made with `uart1` and `uart2`, so the portal enables both.

## Lab content

The labs that run on this machine (steps, setup scripts, checks, solutions and their tests) are kept in the private
repo `opensprig/browser-lab-linux-content`. This repo only builds and publishes the machine.
