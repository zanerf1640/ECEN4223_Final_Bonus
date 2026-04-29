"""
skill_wrapper.py
A small wrapper that exposes publish_move via CLI and as an importable function for the bridge server.

Usage (CLI):
  python skill_wrapper.py --duration 2 --linear 1.0 --angular 0.5

Returns JSON printed to stdout.
"""
import argparse
import json
import sys

from controlrobot.ros_publisher import publish_move, Ros2RuntimeError


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--duration', '-d', type=float, required=True)
    parser.add_argument('--linear', '-l', type=float, default=1.0, help='Linear speed (m/s)')
    parser.add_argument('--angular', '-a', type=float, default=0.0, help='Angular speed (rad/s)')
    parser.add_argument('--telemetry_interval', type=float, default=0.5)
    args = parser.parse_args()

    try:
        result = publish_move(args.duration, args.linear, angular_z=args.angular, telemetry_interval=args.telemetry_interval)
    except Ros2RuntimeError as e:
        print(json.dumps({'error': str(e)}))
        sys.exit(2)
    except Exception as e:
        print(json.dumps({'error': 'unexpected: ' + str(e)}))
        sys.exit(3)

    print(json.dumps(result))


if __name__ == '__main__':
    main()
