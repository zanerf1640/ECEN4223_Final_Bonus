---
name: ControlRobot
description: Moves the Rosmasterx3 robot based on natural language movement commands.
params:
  linear_x:
    type: number
    description: The forward or backward speed. Use 0.5 for forward, -0.5 for backward. Default is 0.0.
  angular_z:
    type: number
    description: The rotational speed. Use 0.5 to turn left, -0.5 to turn right. Default is 0.0.
  duration:
    type: number
    description: How many seconds the robot should perform this action. Default is 1.0.
---

# ControlRobot Skill

Use this skill when the user asks the robot to move. You must translate their request into linear and angular velocities.

## Rules
- If the user says "move forward", set `linear_x` to 0.5 and `angular_z` to 0.0.
- If the user says "move backward", set `linear_x` to -0.5 and `angular_z` to 0.0.
- If the user says "turn left", set `linear_x` to 0.0 and `angular_z` to 0.5.
- If the user says "turn right", set `linear_x` to 0.0 and `angular_z` to -0.5.
- Remember to keep the command set simple and discrete, as the AI is a cognitive layer, not a real-time closed-loop controller.