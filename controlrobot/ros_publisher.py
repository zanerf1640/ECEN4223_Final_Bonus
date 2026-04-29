"""
ros_publisher.py
ROS2 rclpy publisher that publishes geometry_msgs/Twist to /cmd_vel.
Provides publish_move(duration_s, speed_m_s) -> result dict with telemetry.

This module delays importing rclpy until runtime so the bridge server can start even if
ROS2 is not sourced in the environment. The publish_move function requires a sourced
ROS2 environment (rclpy available) when called.
"""
import time
import os

# Default command topic; prefer mecanum drive controller topic in this workspace
DEFAULT_CMD_TOPICS = ['/mecanum_drive_controller/cmd_vel', '/cmd_vel']

class Ros2RuntimeError(RuntimeError):
    pass


def _now_iso():
    return time.strftime('%Y-%m-%dT%H:%M:%S%z', time.localtime())


def publish_move(duration_s: float, linear_x: float = 0.0, angular_z: float = 0.0, telemetry_interval: float = 0.5, timeout: float = 10.0, cmd_topic: str = None):
    """Publish a velocity command to an appropriate cmd_vel topic for duration_s seconds.
    The function will prefer TwistStamped on controller topics if available, falling back to Twist on /cmd_vel.
    Samples telemetry every telemetry_interval seconds and returns a result dict.

    Requires ROS2/rclpy to be available in the runtime environment.
    """
    # Import rclpy and message types at call-time so the module can be imported without ROS2 sourced.
    try:
        import rclpy
        from rclpy.node import Node
        from geometry_msgs.msg import Twist
    except Exception as e:
        raise Ros2RuntimeError('rclpy / ROS2 must be available and sourced in the environment: ' + str(e))

    # initialize rclpy and create a node
    start_time = time.time()
    rclpy.init(args=None)
    node_name = 'controlrobot_publisher_' + str(int(time.time() * 1000) % 100000)
    node = Node(node_name)

    # discover topics and choose command topic
    topic_map = dict(node.get_topic_names_and_types())
    chosen_topic = None
    chosen_type = None
    if cmd_topic:
        if cmd_topic in topic_map:
            chosen_topic = cmd_topic
            chosen_type = topic_map[cmd_topic][0] if topic_map[cmd_topic] else None
        else:
            chosen_topic = cmd_topic
            chosen_type = None
    else:
        for t in DEFAULT_CMD_TOPICS:
            if t in topic_map:
                chosen_topic = t
                chosen_type = topic_map[t][0] if topic_map[t] else None
                break
        if chosen_topic is None:
            # fallback to first default if none listed
            chosen_topic = DEFAULT_CMD_TOPICS[0]

    use_stamped = False
    # determine if subscriber expects TwistStamped (type name contains TwistStamped)
    if chosen_type and 'TwistStamped' in chosen_type:
        use_stamped = True

    # Heuristic: controller topics commonly use TwistStamped (e.g., mecanum_drive_controller)
    if not use_stamped and ('controller' in chosen_topic or 'mecanum' in chosen_topic):
        use_stamped = True

    # import TwistStamped if needed
    TwistStamped = None
    if use_stamped:
        try:
            from geometry_msgs.msg import TwistStamped
            TwistStamped = TwistStamped
        except Exception:
            use_stamped = False

    # create publisher of appropriate type
    if use_stamped and TwistStamped is not None:
        pub = node.create_publisher(TwistStamped, chosen_topic, 10)
    else:
        pub = node.create_publisher(Twist, chosen_topic, 10)

    telemetry = []
    publish_start = time.time()
    next_sample = 0.0

    try:
        # publish loop
        while True:
            now = time.time()
            elapsed = now - publish_start
            if elapsed > duration_s + 1e-6:
                break

            if use_stamped and TwistStamped is not None:
                msg = TwistStamped()
                # set header stamp
                msg.header.stamp = node.get_clock().now().to_msg()
                msg.header.frame_id = 'base_link'
                msg.twist.linear.x = float(linear_x)
                msg.twist.linear.y = 0.0
                msg.twist.linear.z = 0.0
                msg.twist.angular.x = 0.0
                msg.twist.angular.y = 0.0
                msg.twist.angular.z = float(angular_z)
            else:
                msg = Twist()
                msg.linear.x = float(linear_x)
                msg.linear.y = 0.0
                msg.linear.z = 0.0
                msg.angular.x = 0.0
                msg.angular.y = 0.0
                msg.angular.z = float(angular_z)

            pub.publish(msg)

            if elapsed + 1e-6 >= next_sample:
                position = min(linear_x * elapsed, linear_x * duration_s)
                angle = angular_z * elapsed
                telemetry.append({'time_offset_s': round(elapsed, 3), 'position_m': round(position, 6), 'angle_rad': round(angle, 6)})
                next_sample += telemetry_interval

            # let rclpy spin once to process underlying middleware
            rclpy.spin_once(node, timeout_sec=0.05)

        # publish zero to stop
        if use_stamped and TwistStamped is not None:
            stop_msg = TwistStamped()
            stop_msg.header.stamp = node.get_clock().now().to_msg()
            stop_msg.header.frame_id = 'base_link'
            # twist defaults to zero
            pub.publish(stop_msg)
        else:
            stop = Twist()
            pub.publish(stop)
        rclpy.spin_once(node, timeout_sec=0.1)

        end_time = time.time()
        result = {
            'start_timestamp': time.strftime('%Y-%m-%dT%H:%M:%S%z', time.localtime(start_time)),
            'end_timestamp': time.strftime('%Y-%m-%dT%H:%M:%S%z', time.localtime(end_time)),
            'duration_s': round(duration_s, 3),
            'linear_x_m_s': round(linear_x, 6),
            'angular_z_rad_s': round(angular_z, 6),
            'displacement_m': round(linear_x * duration_s, 6),
            'angle_change_rad': round(angular_z * duration_s, 6),
            'telemetry': telemetry,
            'published_topic': chosen_topic,
            'published_message_type': 'TwistStamped' if use_stamped else 'Twist'
        }
        return result
    finally:
        try:
            node.destroy_node()
        except Exception:
            pass
        try:
            rclpy.shutdown()
        except Exception:
            pass
