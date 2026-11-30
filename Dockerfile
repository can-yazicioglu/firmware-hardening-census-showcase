# Pinned container for the pipeline (rule 2.3). The workspace where the study ran
# cannot reach the image registry, so this file is built from scratch and tested
# in CI (.github/workflows/ci.yml, job "container"). Python packages are pinned in
# requirements.txt and requirements-resolver.txt. Everything runs as the
# unprivileged user "census".
# Base image pinned by digest (python:3.13-slim as pulled in CI on 2026-11-29).
FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates poppler-utils \
 && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home census
COPY requirements.txt constraints.txt requirements-resolver.txt /tmp/requirements/
COPY requirements-old/ /tmp/requirements/old/
RUN python -m pip install --no-cache-dir -r /tmp/requirements/requirements.txt -c /tmp/requirements/constraints.txt \
 && python -m venv /opt/census-venv \
 && /opt/census-venv/bin/pip install --no-cache-dir -r /tmp/requirements/requirements-resolver.txt
# the three environments of the old generator check (tools/validate_old_tools.py, scripts/setup_old_tools.sh)
RUN for spec in "oldtools-venv release-generators" "kconfig-1.5.0 esp-idf-kconfig-1" "kconfig-2.5.4 esp-idf-kconfig-2"; do \
      set -- $spec; python -m venv "/opt/old-tools/$1" && "/opt/old-tools/$1/bin/pip" install --no-cache-dir -r "/tmp/requirements/old/$2.txt"; \
    done
ENV OLD_TOOLS_DIR=/opt/old-tools
COPY --chown=census:census . /home/census/firmware-hardening-census
USER census
WORKDIR /home/census/firmware-hardening-census
CMD ["bash"]
