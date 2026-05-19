#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, messagebox
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration
import threading
import sys
from typing import List, Dict

class TrajectoryGUI(Node):
    """Advanced ROS 2 Trajectory GUI Node with presets, validation, and status feedback."""
    
    # Predefined positions (adjust for your robot's kinematics)
    PRESETS: Dict[str, List[float]] = {
        "Home":      [0.0, -0.785, 0.0, 0.0, 0.0, 0.0],
        "Zero":      [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        "Ready":     [0.0, -1.570, 0.0, -1.570, 0.0, 0.0],
        "Folded":    [0.0, -1.000, -1.500, 1.000, 0.500, 0.0],
        "Transport": [0.0, -0.500, -0.500, 0.000, 0.000, 0.0],
        "Max Reach": [0.0, 0.0, 1.570, 0.0, 1.570, 0.0]
    }

    JOINT_NAMES: List[str] = [f"joint_{i}" for i in range(1, 7)]
    
    # Soft joint limits for validation (adjust to your robot's specs)
    JOINT_LIMITS: List[tuple] = [(-3.14, 3.14)] * 6

    def __init__(self):
        super().__init__('trajectory_gui_advanced')
        self.publisher_ = self.create_publisher(
            JointTrajectory, 
            '/joint_trajectory_controller/joint_trajectory', 
            10
        )
        self.get_logger().info("Advanced Trajectory GUI initialized.")

    def send_trajectory(self, positions: List[float], time_sec: float) -> bool:
        """Validate and publish a single-point joint trajectory."""
        if not self._validate_positions(positions):
            self.get_logger().warn("Position validation failed.")
            return False

        msg = JointTrajectory()
        msg.joint_names = self.JOINT_NAMES

        point = JointTrajectoryPoint()
        point.positions = [float(p) for p in positions]

        # The controller only supports position commands.
        # Setting velocities, accelerations, or effort fields causes errors in the joint_trajectory_controller.

        # Safer duration calculation avoiding float precision issues
        total_ns = int(round(time_sec * 1e9))
        sec = total_ns // 1_000_000_000
        nanosec = total_ns % 1_000_000_000
        point.time_from_start = Duration(sec=sec, nanosec=nanosec)

        msg.points.append(point)
        
        try:
            self.publisher_.publish(msg)
            self.get_logger().info(f'Published trajectory: {[f"{p:.3f}" for p in positions]} over {time_sec:.2f}s')
            return True
        except Exception as e:
            self.get_logger().error(f"Failed to publish trajectory: {e}")
            return False

    def _validate_positions(self, positions: List[float]) -> bool:
        """Check if all joint positions are within safe limits."""
        if len(positions) != len(self.JOINT_NAMES):
            return False
        for i, pos in enumerate(positions):
            low, high = self.JOINT_LIMITS[i]
            if not (low <= pos <= high):
                self.get_logger().warn(f"Joint {i+1} value {pos:.3f} out of limits [{low}, {high}]")
                return False
        return True

    def get_preset(self, name: str) -> List[float]:
        """Return preset joint positions by name."""
        return self.PRESETS.get(name, [0.0] * len(self.JOINT_NAMES))


def start_gui(node: TrajectoryGUI):
    """Build and run the Tkinter GUI in the main thread."""
    root = tk.Tk()
    root.title("Advanced Robot Trajectory Controller")
    root.geometry("520x580")
    root.resizable(False, False)

    # Tkinter styling
    style = ttk.Style()
    style.configure("TButton", font=("Segoe UI", 10))
    style.configure("TLabel", font=("Segoe UI", 10))
    style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"))
    style.configure("Status.TLabel", font=("Segoe UI", 9), foreground="#0055aa")

    # Status Bar
    status_var = tk.StringVar(value="Ready")
    ttk.Label(root, textvariable=status_var, style="Status.TLabel", anchor="w").pack(fill="x", padx=12, pady=4)

    # ── Preset Section ──────────────────────────────────────────────────────
    preset_frame = ttk.LabelFrame(root, text="Preset Positions")
    preset_frame.pack(fill="x", padx=12, pady=8)

    preset_var = tk.StringVar(value="Home")
    preset_combo = ttk.Combobox(
        preset_frame, textvariable=preset_var, 
        values=list(node.PRESETS.keys()), state="readonly", font=("Segoe UI", 10)
    )
    preset_combo.pack(side="left", fill="x", expand=True, padx=4)

    def load_preset():
        positions = node.get_preset(preset_var.get())
        for i, pos in enumerate(positions):
            sliders[i].set(pos)
            value_labels[i].config(text=f"{pos:.2f}")
        status_var.set(f"✅ Loaded preset: {preset_var.get()}")

    ttk.Button(preset_frame, text="Load", command=load_preset).pack(side="left", padx=4)

    # ── Joint Sliders Section ───────────────────────────────────────────────
    joint_frame = ttk.LabelFrame(root, text="Joint Angles (radians)")
    joint_frame.pack(fill="x", padx=12, pady=6)

    sliders = []
    value_labels = []

    for i in range(6):
        row = ttk.Frame(joint_frame)
        row.pack(fill="x", padx=8, pady=3)

        ttk.Label(row, text=f"Joint {i+1}:", width=8).pack(side="left")
        
        val_lbl = ttk.Label(row, text="0.00", width=6, anchor="center")
        val_lbl.pack(side="right", padx=4)
        value_labels.append(val_lbl)

        def on_change(val, idx=i, lbl=val_lbl):
            lbl.config(text=f"{float(val):.2f}")
            status_var.set(f"Joint {idx+1} → {float(val):.2f}")

        low, high = node.JOINT_LIMITS[i]
        slider = ttk.Scale(row, from_=low, to=high, orient="horizontal", command=on_change)
        slider.set(0.0)
        slider.pack(side="left", fill="x", expand=True, padx=4)
        sliders.append(slider)

    # ── Duration Section ────────────────────────────────────────────────────
    time_frame = ttk.LabelFrame(root, text="Execution Time (seconds)")
    time_frame.pack(fill="x", padx=12, pady=6)

    time_var = tk.StringVar(value="2.0")
    time_lbl = ttk.Label(time_frame, textvariable=time_var, width=5, anchor="center")
    time_lbl.pack(side="right", padx=4)

    def on_time_change(val):
        time_var.set(f"{float(val):.1f}")

    time_slider = ttk.Scale(time_frame, from_=0.1, to=10.0, orient="horizontal", command=on_time_change)
    time_slider.set(2.0)
    time_slider.pack(side="left", fill="x", expand=True, padx=4)

    # ── Control Buttons ─────────────────────────────────────────────────────
    btn_frame = ttk.Frame(root)
    btn_frame.pack(fill="x", padx=12, pady=12)

    def on_send():
        positions = [s.get() for s in sliders]
        time_sec = float(time_slider.get())

        if not node._validate_positions(positions):
            status_var.set("❌ Error: Position out of limits!")
            messagebox.showwarning("Limit Violation", "One or more joints exceed safe limits.")
            return

        success = node.send_trajectory(positions, time_sec)
        status_var.set("✅ Trajectory published" if success else "❌ Publish failed")

    def on_reset():
        for i in range(6):
            sliders[i].set(0.0)
            value_labels[i].config(text="0.00")
        time_slider.set(2.0)
        time_var.set("2.0")
        status_var.set("🔄 Reset to defaults")

    ttk.Button(btn_frame, text="📤 Send Trajectory", command=on_send).pack(side="left", fill="x", expand=True, padx=4)
    ttk.Button(btn_frame, text="↺ Reset", command=on_reset).pack(side="left", fill="x", expand=True, padx=4)

    # ── Clean Shutdown ──────────────────────────────────────────────────────
    def on_closing():
        status_var.set("🔌 Shutting down ROS 2 node...")
        root.update_idletasks()
        rclpy.shutdown()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()


def main(args=None):
    """Entry point: initialize ROS 2, spin in background thread, launch GUI."""
    try:
        rclpy.init(args=args)
        node = TrajectoryGUI()
        
        # Spin ROS 2 in a daemon thread so it doesn't block Tkinter
        spin_thread = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
        spin_thread.start()

        start_gui(node)
        
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.shutdown()
        if spin_thread.is_alive():
            spin_thread.join(timeout=2.0)
        sys.exit(0)


if __name__ == '__main__':
    main()