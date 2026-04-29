#!/bin/bash
set -e
# source ROS2 and token env
. /home/zane-francis/ros2_ws/install/setup.bash
set -a; . /home/zane-francis/ros2_ws/Discord_Token.env; set +a
export PYTHONPATH="/home/zane-francis/.openclaw/workspace:$PYTHONPATH"
exec ".venv/bin/python3" bridge/bridge_server.py
