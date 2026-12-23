from glob import glob
import os

from setuptools import find_packages, setup
package_name = 'focus_shield'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob(os.path.join('launch', '*.launch.py'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='maru17',
    maintainer_email='takettym01@gmail.com',
    description='Pomodoro timer and screen-time intervention node to prevent endless scrolling',
    license='BSD-3-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'focus_shield = focus_shield.focus_shield:main',
        ],
    },
)
