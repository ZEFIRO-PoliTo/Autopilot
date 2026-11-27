#!/usr/bin/env python3
"""Offline ROS 2 timestamp-matching exercise; no nodes or network I/O."""
from message_filters import SimpleFilter, TimeSynchronizer
from sensor_msgs.msg import CameraInfo, Image


def message(kind, sec, nanosec, frame='test_optical_frame'):
    msg = kind()
    msg.header.stamp.sec = sec
    msg.header.stamp.nanosec = nanosec
    msg.header.frame_id = frame
    return msg


def run_case(name, inputs, expected_pairs, expected_frame_matches):
    first, second = SimpleFilter(), SimpleFilter()
    sync = TimeSynchronizer([first, second], queue_size=5)
    results = []
    sync.registerCallback(lambda a, b: results.append((a, b)))
    for index, msg in inputs:
        (first, second)[index].signalMessage(msg)
    if len(results) != expected_pairs:
        raise AssertionError(f'{name}: expected {expected_pairs} pairs, got {len(results)}')
    actual = [a.header.frame_id == b.header.frame_id for a, b in results]
    if actual != expected_frame_matches:
        raise AssertionError(f'{name}: unexpected frame comparison {actual}')
    print(f'PASS: {name}')


def main():
    image = message(Image, 123, 456)
    info = message(CameraInfo, 123, 456)
    run_case('equal timestamps', [(0, image), (1, info)], 1, [True])
    run_case('different timestamps', [(0, image), (1, message(CameraInfo, 123, 457))], 0, [])
    run_case('reverse arrival order', [(1, info), (0, image)], 1, [True])
    run_case('missing second message', [(0, image)], 0, [])
    run_case('equal timestamps but different frames', [(0, image), (1, message(CameraInfo, 123, 456, 'other_frame'))], 1, [False])
    print('PASS: offline timestamp exercise (5 checks)')


if __name__ == '__main__':
    main()
