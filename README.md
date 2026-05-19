# ROS 2 6-DOF Robotic Arm Software Stack

Welcome to the complete ROS 2 Humble software stack for your 6-Degrees of Freedom (6-DOF) robotic arm. This repository contains everything required to simulate, visualize, and physically control the robot using modern ROS 2 paradigms, `ros2_control` hardware abstraction, and custom Python GUI interfaces.

---

## 🏗️ Architecture Overview

This project heavily leverages the **ROS 2 Control** framework. The architecture is split into three core packages to maintain modularity and reusability:

### 1. `robot_description` (URDF & Kinematics)
This package is the single source of truth for the robot's physical properties.
- **`urdf/robot.urdf.xacro`**: Contains the macro-driven Unified Robot Description Format. It defines the rigid body links, collision meshes, visual geometries, and the dynamic joints of the robot. 
  - **Joints**: Defined as `joint_1` through `joint_6`.
  - **Limits**: Soft limits are configured dynamically (e.g., `-PI` to `PI` for revolute joints).
- **`rviz/view_robot.rviz`**: Pre-configured visualization settings to easily view the robot's state, TF tree, and mesh geometries in RViz2 without manually adding displays.

### 2. `robot_hardware` (ros2_control Abstraction)
This package bridges the gap between ROS 2 high-level commands and low-level motor drivers.
- **Hardware Plugin**: Implements the `RobotSystemPositionOnly` interface. This plugin acts as a `SystemInterface` in the `ros2_control` lifecycle.
- **Read/Write Cycle**: During the 100 Hz control loop, this plugin reads current joint positions from the physical motors (or a simulator) and writes the commanded positions derived from the ROS 2 controllers.

### 3. `robot_bringup` (Launch & High-Level Control)
This package binds everything together. It launches the controller manager, loads the controllers, and provides user interfaces.
- **`config/robot_controllers.yaml`**: The configuration file for the `controller_manager`. It defines:
  - `joint_state_broadcaster`: Publishes the current state of the hardware to `/joint_states`.
  - `joint_trajectory_controller`: A position-based controller that interpolates waypoints to ensure smooth movement across all 6 joints simultaneously.
- **`launch/robot_control.launch.py`**: The main entry point for physical operation. It spawns the `controller_manager` and loads the active controllers.
- **`launch/view_robot.launch.py`**: A debugging launch file that opens RViz2, `robot_state_publisher`, and the custom Trajectory GUI for isolated testing.
- **`scripts/trajectory_gui.py`**: A highly advanced, Tkinter-based interactive GUI for sending synchronous `JointTrajectory` commands.

---

## 🖥️ Advanced Trajectory GUI (`trajectory_gui.py`)

To make interaction seamless, we developed a custom Graphical User Interface. 

### Features:
1. **Synchronous 6-Axis Control**: Sliders natively mapped from `-3.14` to `3.14` radians for manual manipulation.
2. **Kinematic Presets**: One-click deployments to safe configurations:
   - *Home* (0.0, -0.785, 0.0, 0.0, 0.0, 0.0)
   - *Folded* (0.0, -1.0, -1.5, 1.0, 0.5, 0.0)
   - *Max Reach*, *Transport*, and *Zero* modes.
3. **Execution Timing**: A dynamic duration slider allows you to specify exactly how many seconds the hardware should take to interpolate to the requested waypoint.
4. **Safety Validation**: Pre-flight checks ensure that requested commands do not violate the hardware limits defined in the URDF before publishing to the ROS 2 network.

---

## 🚀 Installation & Setup

### Prerequisites
* **Operating System**: Ubuntu 22.04 LTS
* **ROS Distribution**: ROS 2 Humble Hawksbill
* **Dependencies**: `ros-humble-ros2-control`, `ros-humble-ros2-controllers`, `ros-humble-xacro`, `python3-tk`

### Building the Workspace
Assuming you have cloned this repository into a ROS 2 workspace (e.g., `~/Desktop/ros2_ws/src`):

```bash
# 1. Navigate to the root of your workspace
cd ~/Desktop/ros2_ws

# 2. Resolve dependencies (optional but recommended)
rosdep install --from-paths src -y --ignore-src

# 3. Build the packages using colcon
colcon build --symlink-install

# 4. Source the built overlay
source install/setup.bash
```
> *Tip: Add `source ~/Desktop/ros2_ws/install/setup.bash` to your `~/.bashrc` to avoid sourcing it in every new terminal.*

---

## 🕹️ Operational Workflows

### Mode A: Full Hardware / Controller Operation
This is the standard mode for operating the robot or its high-fidelity simulation.

**Terminal 1: Start the Core Controllers**
```bash
ros2 launch robot_bringup robot_control.launch.py
```
*What happens here:* The `robot_state_publisher` loads the URDF. The `ros2_control` node activates the `RobotSystemPositionOnly` hardware interface. The `joint_state_broadcaster` and `joint_trajectory_controller` are spawned.

**Terminal 2: Launch the GUI Command Interface**
```bash
ros2 run robot_bringup trajectory_gui.py
```
*What happens here:* The GUI initializes a node that connects to the `/joint_trajectory_controller/joint_trajectory` topic. When you click "Send Trajectory", it calculates duration and publishes the waypoint for the controller manager to execute.

### Mode B: Visualization & Debugging Only
If you are modifying the URDF meshes, tweaking joint limits, or developing kinematics without running the heavy control loop, use this mode.

```bash
ros2 launch robot_bringup view_robot.launch.py
```
*What happens here:* It opens RViz2 and automatically starts the `trajectory_gui.py` so you can visually verify kinematic constraints in the simulator.

---

## 🐞 Troubleshooting

* **Error: `Trajectories with effort fields are currently not supported.`**
  * *Cause:* In ROS 2 Humble, if a controller is strictly configured for `position` interfaces, sending `effort` arrays causes an exception.
  * *Fix:* Ensure the GUI (or any other publisher) only populates the `positions` and `time_from_start` fields of the `JointTrajectoryPoint` message. The provided `trajectory_gui.py` handles this correctly.
* **RViz2 Model is Flickering / Seizing**
  * *Cause:* You likely have both `joint_state_publisher_gui` and `joint_state_broadcaster` running simultaneously. Both are attempting to publish conflicting data to the `/joint_states` topic.
  * *Fix:* Ensure `view_robot.launch.py` (which uses the GUI publisher) and `robot_control.launch.py` (which uses the broadcaster) are not running at the same time.

---

## 📝 License
This project is open-source and available for educational and commercial development.
