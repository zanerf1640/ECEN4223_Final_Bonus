#!/bin/bash
set -e
. /home/zane-francis/ros2_ws/install/setup.bash
set -a; . /home/zane-francis/ros2_ws/Discord_Token.env; set +a
export PYTHONPATH="/home/zane-francis/.openclaw/workspace:$PYTHONPATH"
exec ".venv/bin/python3" discord_bot/bot.py
