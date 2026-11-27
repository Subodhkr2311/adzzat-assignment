FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
# gnucobol: the toolchain the task is about.
# python3 + pytest: used only by the verifier (tests are copied in at grading time).
RUN apt-get update \
 && apt-get install -y --no-install-recommends gnucobol python3 python3-pytest \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY app/ /app/
RUN cobc -x -o interest interest.cbl
