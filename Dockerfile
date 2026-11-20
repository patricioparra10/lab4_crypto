FROM ubuntu:24.04

RUN apt-get update && \
    apt-get install -y openssh-server && \
    mkdir /var/run/sshd && \
    echo 'root:password!' | chpasswd && \
    rm -f /etc/ssh/ssh_host_*

RUN ssh-keygen -t ed25519 -f /etc/ssh/ssh_host_ed25519_key -N ""

COPY sshd_config /etc/ssh/sshd_config

EXPOSE 22
CMD ["/usr/sbin/sshd", "-D"]