#!/usr/bin/env python
import rospy
from sensor_msgs.msg import Image

rospy.init_node('fake_camera')
pub = rospy.Publisher('/camera/image_raw', Image, queue_size=1)

w, h = 320, 240
rate = rospy.Rate(10)
t = 0

while not rospy.is_shutdown():
    img = Image()
    img.header.stamp = rospy.Time.now()
    img.header.frame_id = 'camera_link'
    img.height = h
    img.width = w
    img.encoding = 'rgb8'
    img.is_bigendian = 0
    img.step = w * 3

    data = bytearray()
    for y in range(h):
        for x in range(w):
            r = (x + t) % 256
            g = (y + t) % 256
            b = 120
            data.extend([r, g, b])

    img.data = bytes(data)
    pub.publish(img)
    t = (t + 5) % 256
    rate.sleep()
