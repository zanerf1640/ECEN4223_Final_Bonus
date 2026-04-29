# controlrobot Skill

This is a minimal skill shim that exposes the controlrobot functionality for OpenClaw sessions or local use. It is not automatically registered with any gateway — use the bridge server or session_spawn to run movement commands.

Files
- ros_publisher.py — publishes geometry_msgs/Twist to /cmd_vel via rosbridge.
- skill_wrapper.py — CLI wrapper to call publish_move and return JSON.

Usage
- To run locally and move the simulated robot:
  - Ensure rosbridge is running and accessible (default ws://localhost:9090).
  - Install dependencies: pip install roslibpy flask discord.py aiohttp python-dotenv
  - Start the bridge server: python bridge/bridge_server.py
  - Start the Discord bot (if using): set DISCORD_TOKEN and run python discord_bot/bot.py

Security
- Do NOT paste your Discord token into chat. Put it in a .env file or export DISCORD_TOKEN in the runner environment.

Notes
- This implementation is designed for a local Gazebo + rosbridge setup. If you use ROS2 or a different topic name, edit ros_publisher.py accordingly.
