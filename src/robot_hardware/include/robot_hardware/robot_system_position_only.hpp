#ifndef ROBOT_HARDWARE__ROBOT_SYSTEM_POSITION_ONLY_HPP_
#define ROBOT_HARDWARE__ROBOT_SYSTEM_POSITION_ONLY_HPP_
#include <vector>
#include "hardware_interface/system_interface.hpp"
#include "hardware_interface/handle.hpp"
#include "hardware_interface/hardware_info.hpp"
#include "hardware_interface/types/hardware_interface_return_values.hpp"
#include "rclcpp/macros.hpp"
namespace robot_hardware
{
class RobotSystemPositionOnlyHardware : public hardware_interface::SystemInterface
{
public:
  RCLCPP_SHARED_PTR_DEFINITIONS(RobotSystemPositionOnlyHardware)
  hardware_interface::CallbackReturn on_init(const hardware_interface::HardwareInfo & info) override;
  std::vector<hardware_interface::StateInterface> export_state_interfaces() override;
  std::vector<hardware_interface::CommandInterface> export_command_interfaces() override;
  hardware_interface::return_type read(const rclcpp::Time & time, const rclcpp::Duration & period) override;
  hardware_interface::return_type write(const rclcpp::Time & time, const rclcpp::Duration & period) override;
private:
  std::vector<double> hw_commands_;
  std::vector<double> hw_states_;
};
}
#endif