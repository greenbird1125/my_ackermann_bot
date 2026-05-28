#!/usr/bin/env python
import rospy, math, tf
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Quaternion

linear = 0.0
angular = 0.0

x = 0.0
y = 0.0
th = 0.0
wheel_pos = 0.0

def cmd_cb(msg):
    global linear, angular
    linear = msg.linear.x
    angular = msg.angular.z

rospy.init_node('arbotix_like_controller')

rospy.Subscriber('/cmd_vel', Twist, cmd_cb)

joint_pub = rospy.Publisher('/joint_states', JointState, queue_size=10)
odom_pub = rospy.Publisher('/odom', Odometry, queue_size=10)

br = tf.TransformBroadcaster()

rate = rospy.Rate(30)
last_time = rospy.Time.now()

while not rospy.is_shutdown():
    now = rospy.Time.now()
    dt = (now - last_time).to_sec()
    last_time = now

    x += linear * math.cos(th) * dt
    y += linear * math.sin(th) * dt
    th += angular * dt

    wheel_pos += linear * dt / 0.1
    steer = max(min(angular * 0.5, 0.6), -0.6)

    q = tf.transformations.quaternion_from_euler(0, 0, th)

    br.sendTransform(
        (x, y, 0),
        q,
        now,
        'base_link',
        'odom'
    )

    js = JointState()
    js.header.stamp = now
    js.name = [
        'front_left_steer_joint',
        'front_right_steer_joint',
        'front_left_wheel_joint',
        'front_right_wheel_joint',
        'rear_left_wheel_joint',
        'rear_right_wheel_joint'
    ]
    js.position = [
        steer,
        steer,
        wheel_pos,
        wheel_pos,
        wheel_pos,
        wheel_pos
    ]
    joint_pub.publish(js)

    odom = Odometry()
    odom.header.stamp = now
    odom.header.frame_id = 'odom'
    odom.child_frame_id = 'base_link'
    odom.pose.pose.position.x = x
    odom.pose.pose.position.y = y
    odom.pose.pose.orientation = Quaternion(*q)
    odom.twist.twist.linear.x = linear
    odom.twist.twist.angular.z = angular
    odom_pub.publish(odom)

    rate.sleep()
