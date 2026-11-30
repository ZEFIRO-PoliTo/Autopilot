import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'zefiro_demo_filter'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Zefiro Autonomy Team',
    maintainer_email='team@zefiro.local',
    description='Demo con filtro di voto ridondante su 3 sensori di distanza',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'clearance_filter_node = zefiro_demo_filter.clearance_filter_node:main',
        ],
    },
)