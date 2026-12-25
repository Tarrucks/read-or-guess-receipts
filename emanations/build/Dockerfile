# syntax=docker/dockerfile:1
# CPU-only environment for Read or Guess Study 5.
# It runs the published deep-tempest DRUNet (reconstruction only) and Tesseract.
# Nothing from the capture side (GNU Radio, gr-tempest, SDR drivers) is installed.
FROM python:3.12-slim-bookworm
ENV DEBIAN_FRONTEND=noninteractive PYTHONHASHSEED=0 OMP_NUM_THREADS=4 \
    PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN apt-get update && apt-get install -y --no-install-recommends \
        tesseract-ocr tesseract-ocr-eng libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
# Optional `--secret id=ca,src=<bundle>` lets pip trust a TLS-intercepting proxy
# without baking the certificate into the image. Without it this is a no-op.
RUN --mount=type=secret,id=ca,required=false \
    if [ -s /run/secrets/ca ]; then export PIP_CERT=/run/secrets/ca; fi \
 && pip install -r /tmp/requirements.txt \
 && pip install torch==2.5.1+cpu torchvision==0.20.1+cpu --index-url https://download.pytorch.org/whl/cpu
WORKDIR /work
