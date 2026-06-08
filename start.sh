#!/usr/bin/env bash
#
# Start the TTS Server.
#
# Creates the virtualenv and installs the package on first run, then launches
# the server. Configuration is read from the environment (see README.md);
# sensible defaults are applied below.
#
# Usage:
#   ./start.sh                 # start with defaults / current env
#   TTS_PORT=9000 ./start.sh   # override any TTS_* variable
#
PYTHONPATH=src uvicorn tts_server.app:create_app --factory --port 8001 --reload