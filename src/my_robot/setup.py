from setuptools import find_packages, setup

package_name = 'my_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
    ('share/ament_index/resource_index/packages',
        ['resource/my_robot']),
    ('share/my_robot', ['package.xml']),
    ('share/my_robot/launch', ['launch/start.launch.py']),
    ('share/my_robot/urdf', ['urdf/robot.urdf.xacro']),
    ('share/my_robot/worlds', ['worlds/obstacles.sdf']),
],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='vboxuser',
    maintainer_email='vboxuser@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': ['obstacle_avoider = my_robot.obstacle_avoider:main',
        ],
    },
)
