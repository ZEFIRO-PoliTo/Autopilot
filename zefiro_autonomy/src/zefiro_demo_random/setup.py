import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'zefiro_demo_random'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Zefiro Autonomy Team',
    maintainer_email='team@zefiro.local',
    description='Demo con sensore di distanza frontale randomizzato per Zefiro Autopilot',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'random_front_clearance_node = zefiro_demo_random.random_front_clearance_node:main',
        ],
    },
)