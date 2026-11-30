# ROS 2 – TurtleBot3 Perception and Navigation

## Overview

This project explores fundamental concepts in robotic perception, navigation, and control using ROS 2 and TurtleBot3 in the Gazebo simulation environment.

## Technologies
- Ubuntu 22.04
- ROS 2 Humble
- Python 3
- Gazebo
- TurtleBot3
- LiDAR
- TF2
- RViz2

## Implemented Functionalities
- Circular motion: Control of the robot's linear and angular velocities.
- Go-to-goal navigation: Navigation toward a specified target position.
- LiDAR perception: Processing laser scan measurements to obtain information about the surrounding environments
- Coordinate transformations: Working with coordinate frames and spatial transformations using TF2
- Object following: Maintaining a desired distance from an object using LiDAR feedback and proportional control
- Object mapping: Collecting spatial measurements while navigating around a target object
- Data recording: Recording spatial measurements for subsequent visualization and analysis

## Object Mapping
The mapping controller uses a finite-state machine consisting of three states:
- **APPROACH:** Navigate toward the target object
- **ALIGN:** Adjust the robot's orientation relative to the object
- **FOLLOW:** Navigate around the object while maintaining a desired distance using LiDAR feedback
The controller subscribes to the `/scan` topic to process LiDAR measurements and publishes velocity commands through the `/cmd_vel` topic

## Repository Structure
```text
lab3_ws/
├── src/
│   └── lab3_perception/
│       ├── lab3_perception/
│       │   ├── dynamic_tf_broadcaster.py
│       │   ├── turtlebot3_circle.py
│       │   ├── turtlebot3_go2goal.py
│       │   ├── turtlebot3_laserscan.py
│       │   ├── turtlebot3_mapping.py
│       │   └── turtlebot3_recorder.py
│       ├── launch/
│       ├── resource/
│       ├── test/
│       ├── package.xml
│       ├── setup.cfg
│       └── setup.py
├── task4_map.png
├── task4_points.csv
├── .gitignore
└── README.md
```

## Installation
1. Ensure that ROS 2 Humble, Gazebo, TurtleBot3 simulation packages and colcon are installed

2. Clone the repository:
```
git clone https://github.com/sisisila/ROS2-Perception-Lab.git lab3_ws
cd lab3_ws
```

3. Source ROS 2 and install the declared dependencies:
```
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
```

4. Build and source the workspace:
```
colcon build
source install/setup.bash
```

## Simulation Results
The robot successfully navigated around a target object and collected LiDAR measurements to reconstruct its shape!!

![Object mapping results](task4_map.png)

The recorded spatial measurements are available in [task4_points.csv](task4_points.csv).
