FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    socat \
    netcat-traditional \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 -s /bin/sh ctf

WORKDIR /home/ctf

COPY *problem*.elf /home/ctf/atm_problem.elf
COPY flag.txt /home/ctf/flag.txt

RUN chown -R root:root /home/ctf && \
    chmod 555 /home/ctf && \
    chmod 555 /home/ctf/atm_problem.elf && \
    chmod 444 /home/ctf/flag.txt

USER ctf

ENV PORT=1337
EXPOSE ${PORT}

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD nc -z 127.0.0.1 ${PORT} || exit 1

CMD exec socat TCP-LISTEN:${PORT},reuseaddr,fork EXEC:"/home/ctf/atm_problem.elf",stderr
