"""
bridge_server.py
A small Flask HTTP bridge that accepts /move and /stop requests from the Discord bot and calls the controlrobot skill.

Environment variables:
 - HOST (default 0.0.0.0)
 - PORT (default 5000)
 - TELEMETRY_INTERVAL (default 0.5)

POST /move  -> JSON {"duration": float, "speed": float }
POST /stop  -> immediate publish zero Twist (duration=0, speed=0)

Note: publish_move uses ROS2 (rclpy) and requires ROS2 to be sourced in the environment when called.
"""
import os
import time
from flask import Flask, request, jsonify

from controlrobot.ros_publisher import publish_move, Ros2RuntimeError

app = Flask(__name__)

TELEMETRY_INTERVAL = float(os.environ.get('TELEMETRY_INTERVAL', '0.5'))

@app.route('/move', methods=['POST'])
def move():
    data = request.get_json(force=True)
    if not data:
        return jsonify({'error': 'JSON body required'}), 400
    duration = float(data.get('duration', 2.0))
    linear = float(data.get('speed', data.get('linear', 1.0)))
    angular = float(data.get('angular', 0.0))
    try:
        result = publish_move(duration, linear, angular_z=angular, telemetry_interval=TELEMETRY_INTERVAL)
    except Ros2RuntimeError as e:
        return jsonify({'error': str(e)}), 502
    except Exception as e:
        return jsonify({'error': 'unexpected: ' + str(e)}), 500
    return jsonify(result)

@app.route('/stop', methods=['POST'])
def stop():
    # publish zero velocity for a short moment to stop the robot
    try:
        publish_move(0.01, 0.0, telemetry_interval=TELEMETRY_INTERVAL)
    except Exception:
        # best-effort
        pass
    return jsonify({'result': 'stopped'})

if __name__ == '__main__':
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', '5000'))
    app.run(host=host, port=port)
