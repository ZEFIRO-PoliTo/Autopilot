#!/usr/bin/env python3
"""Standalone ROS 2 synthetic message serialization exercise; no nodes or topics."""
import struct
from rclpy.serialization import serialize_message, deserialize_message
from sensor_msgs.msg import Image, CameraInfo


def require(condition, label):
    if not condition:
        raise RuntimeError(f'FAIL: {label}')
    print(f'PASS: {label}')


def main():
    image = Image()
    image.header.stamp.sec = 123
    image.header.stamp.nanosec = 456
    image.header.frame_id = 'synthetic_optical_frame'
    image.height, image.width = 6, 8
    image.encoding = '32FC1'
    image.is_bigendian = 0
    image.step = 32
    image.data = list(struct.pack('<48f', *([5.0] * 48)))

    info = CameraInfo()
    info.header = image.header
    info.height, info.width = image.height, image.width
    # Illustrative ideal calibration for this exercise only.
    info.distortion_model = 'plumb_bob'
    info.d = [0.0] * 5
    info.k = [8.0, 0.0, 3.5, 0.0, 8.0, 2.5, 0.0, 0.0, 1.0]
    info.r = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
    info.p = [8.0, 0.0, 3.5, 0.0, 0.0, 8.0, 2.5, 0.0, 0.0, 0.0, 1.0, 0.0]

    restored_image = deserialize_message(serialize_message(image), Image)
    restored_info = deserialize_message(serialize_message(info), CameraInfo)
    for name, original, restored in [('Image', image, restored_image), ('CameraInfo', info, restored_info)]:
        require(restored.header.stamp.sec == original.header.stamp.sec and
                restored.header.stamp.nanosec == original.header.stamp.nanosec,
                name + ' timestamp')
        require(restored.header.frame_id == original.header.frame_id, name + ' frame')
        require((restored.width, restored.height) == (original.width, original.height), name + ' dimensions')
    require((restored_image.encoding, restored_image.step, restored_image.is_bigendian) ==
            (image.encoding, image.step, image.is_bigendian), 'Image layout')
    require(len(restored_image.data) == 192 and bytes(restored_image.data) == bytes(image.data), 'Image payload')
    require(all(list(getattr(restored_info, name)) == list(getattr(info, name))
                for name in ('d', 'k', 'r', 'p')) and restored_info.distortion_model == info.distortion_model,
            'CameraInfo calibration fields')
    print('PASS: synthetic serialization round trip (9 checks)')


if __name__ == '__main__':
    main()
