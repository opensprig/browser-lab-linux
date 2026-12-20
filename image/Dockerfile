# OpenSprig "Linux in the browser" lab image: Alpine Linux (32-bit x86) booted by v86 from a 9p root filesystem.
# Built by build.sh (GitHub Actions publishes it to GitHub Pages). Keep it small: learners download it on demand.
FROM i386/alpine:3.20

RUN apk add --no-cache \
      linux-virt linux-firmware-none openrc alpine-base agetty mkinitfs \
      bash bash-completion coreutils util-linux util-linux-login shadow sudo \
      nano vim less man-pages mandoc file findutils grep sed gawk tar gzip xz \
      procps psmisc iproute2 tree acl attr \
 && rm -rf /var/cache/apk/*

# Boot from the 9p filesystem: the initramfs needs the virtio and 9p modules.
RUN echo 'features="base virtio 9p"' > /etc/mkinitfs/mkinitfs.conf \
 && mkinitfs -F "base virtio 9p" "$(cat /usr/share/kernel/virt/kernel.release)"

# The learner: user "student" (password "student"), allowed to use sudo, logged in automatically on the serial
# console that the lab terminal shows.
RUN adduser -D -s /bin/bash student \
 && echo "student:student" | chpasswd \
 && echo "root:opensprig" | chpasswd \
 && echo "student ALL=(ALL) ALL" > /etc/sudoers.d/student && chmod 0440 /etc/sudoers.d/student \
 && echo "student ALL=(root) NOPASSWD: /bin/date -s *" > /etc/sudoers.d/zz-clock && chmod 0440 /etc/sudoers.d/zz-clock

RUN sed -i 's/^tty[0-9].*$//' /etc/inittab \
 && echo 'ttyS0::respawn:/sbin/agetty --autologin student --noclear -L 115200 ttyS0 vt100' >> /etc/inittab \
 && echo 'ttyS1::respawn:/usr/local/sbin/lab-helper' >> /etc/inittab \
 && echo 'ttyS2::respawn:/sbin/agetty --autologin student --noclear -L 115200 ttyS2 vt100' >> /etc/inittab \
 && echo 'opensprig-lab' > /etc/hostname \
 && echo 'hostname="opensprig-lab"' > /etc/conf.d/hostname \
 && rc-update add devfs sysinit && rc-update add procfs sysinit && rc-update add sysfs sysinit \
 && rc-update add hostname boot && rc-update add bootmisc boot

COPY motd /etc/motd
# The lab helper: runs the portal's check and setup scripts as root on the second serial port (see lab-helper.sh).
COPY lab-helper.sh /usr/local/sbin/lab-helper
RUN chmod 0755 /usr/local/sbin/lab-helper
COPY bashrc /home/student/.bashrc
# The console logs in with a login shell, which reads .bash_profile, not .bashrc.
RUN printf '[ -f ~/.bashrc ] && . ~/.bashrc\n' > /home/student/.bash_profile
# Starter files for the labs (Linux basics: practice/).
COPY home/ /home/student/
RUN chown -R student:student /home/student
