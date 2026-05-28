#!/usr/bin/env python
import rospy
from geometry_msgs.msg import Twist
from std_msgs.msg import Float64

wheel_radius = 0.1
linear = 0.0
angular = 0.0

def cb(msg):
    global linear, angular
    linear = msg.linear.x
    angular = msg.angular.z

rospy.init_node('ros_control_cmd_bridge')
rospy.Subscriber('/cmd_vel', Twist, cb)

rear_left_pub = rospy.Publisher('/rear_left_wheel_velocity_controller/command', Float64, queue_size=1)
rear_right_pub = rospy.Publisher('/rear_right_wheel_velocity_controller/command', Float64, queue_size=1)
front_left_pub = rospy.Publisher('/front_left_steer_position_controller/command', Float64, queue_size=1)
front_right_pub = rospy.Publisher('/front_right_steer_position_controller/command', Float64, queue_size=1)

rate = rospy.Rate(30)

while not rospy.is_shutdown():
    wheel_vel = linear / wheel_radius
    steer = max(min(angular * 0.5, 0.6), -0.6)

    rear_left_pub.publish(Float64(wheel_vel))
    rear_right_pub.publish(Float64(wheel_vel))
    front_left_pub.publish(Float64(steer))
    front_right_pub.publish(Float64(steer))

    rate.sleep()
