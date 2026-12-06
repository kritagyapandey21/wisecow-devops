FROM debian:bookworm-slim

# wisecow.sh needs cowsay, fortune and an OpenBSD netcat (supports `nc -lN`)
RUN apt-get update \
    && apt-get install -y --no-install-recommends cowsay fortune-mod fortunes-min netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# cowsay/fortune install into /usr/games on Debian
ENV PATH="/usr/games:${PATH}"

# Run as an unprivileged user; the script creates a FIFO in its working dir
RUN useradd --system --uid 10001 --create-home --home-dir /app wisecow
WORKDIR /app
COPY --chown=wisecow:wisecow wisecow.sh /app/wisecow.sh
RUN chmod +x /app/wisecow.sh
USER 10001

EXPOSE 4499
CMD ["/app/wisecow.sh"]
