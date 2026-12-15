// Recovered from thesis Appendix H. The package header and build files are required.
namespace ddsm_hardware
{

DDSMHardwareInterface::DDSMHardwareInterface()
: serial_fd_(-1),
  wheel_radius_(0.05),
  wheel_separation_(0.30),
  rpm_limit_(330),
  accel_time_(0),
  brake_(0)
{
}

DDSMHardwareInterface::~DDSMHardwareInterface()
{
  close_serial_port();
}

hardware_interface::CallbackReturn DDSMHardwareInterface::on_init(
  const hardware_interface::HardwareInfo & info)
{
  if (hardware_interface::SystemInterface::on_init(info) !=
      hardware_interface::CallbackReturn::SUCCESS)
  {
    return hardware_interface::CallbackReturn::ERROR;
  }

  port_ = info_.hardware_parameters["port"];
  baudrate_ = std::stoi(info_.hardware_parameters["baudrate"]);
  wheel_radius_ = std::stod(info_.hardware_parameters["wheel_radius"]);
  wheel_separation_ = std::stod(info_.hardware_parameters["wheel_separation"]);
  rpm_limit_ = std::stoi(info_.hardware_parameters["rpm_limit"]);

  if (info_.hardware_parameters.count("accel_time")) {
    accel_time_ = std::stoi(info_.hardware_parameters["accel_time"]);
  }
  if (info_.hardware_parameters.count("brake")) {
    brake_ = std::stoi(info_.hardware_parameters["brake"]);
  }
  auto parse_csv = [](std::string csv) {

    std::vector<int> vals;
    size_t pos = 0;
    while ((pos = csv.find(',')) != std::string::npos) {
      vals.push_back(std::stoi(csv.substr(0, pos)));
      csv.erase(0, pos + 1);
    }
    vals.push_back(std::stoi(csv));
    return vals;
  };

  motor_ids_ = parse_csv(info_.hardware_parameters["motor_ids"]);
  const std::vector<int> directions =
    parse_csv(info_.hardware_parameters["motor_directions"]);

  for (size_t i = 0; i < motor_ids_.size() && i < directions.size(); ++i) {
    motor_directions_[motor_ids_[i]] = directions[i];
  }

  hw_positions_.resize(info_.joints.size(), 0.0);
  hw_velocities_.resize(info_.joints.size(), 0.0);
  hw_commands_.resize(info_.joints.size(), 0.0);

  for (size_t i = 0; i < info_.joints.size(); ++i) {
    joint_to_motor_id_[info_.joints[i].name] = motor_ids_[i];
  }

  return hardware_interface::CallbackReturn::SUCCESS;
}

hardware_interface::CallbackReturn DDSMHardwareInterface::on_configure(
  const rclcpp_lifecycle::State & /*previous_state*/)
{
  if (!open_serial_port()) {
    return hardware_interface::CallbackReturn::ERROR;
  }
  return hardware_interface::CallbackReturn::SUCCESS;
}

std::vector<hardware_interface::StateInterface>
DDSMHardwareInterface::export_state_interfaces()
{
  std::vector<hardware_interface::StateInterface> state_interfaces;
  for (size_t i = 0; i < info_.joints.size(); ++i) {

    state_interfaces.emplace_back(info_.joints[i].name,
      hardware_interface::HW_IF_POSITION, &hw_positions_[i]);
    state_interfaces.emplace_back(info_.joints[i].name,
      hardware_interface::HW_IF_VELOCITY, &hw_velocities_[i]);
  }
  return state_interfaces;
}

std::vector<hardware_interface::CommandInterface>
DDSMHardwareInterface::export_command_interfaces()
{
  std::vector<hardware_interface::CommandInterface> command_interfaces;
  for (size_t i = 0; i < info_.joints.size(); ++i) {
    command_interfaces.emplace_back(info_.joints[i].name,
      hardware_interface::HW_IF_VELOCITY, &hw_commands_[i]);
  }
  return command_interfaces;
}

hardware_interface::CallbackReturn DDSMHardwareInterface::on_activate(
  const rclcpp_lifecycle::State & /*previous_state*/)
{
  for (int motor_id : motor_ids_) {
    set_motor_velocity_mode(motor_id);
    usleep(10000);
  }
  return hardware_interface::CallbackReturn::SUCCESS;
}

hardware_interface::CallbackReturn DDSMHardwareInterface::on_deactivate(
  const rclcpp_lifecycle::State & /*previous_state*/)
{
  close_serial_port();
  return hardware_interface::CallbackReturn::SUCCESS;
}

hardware_interface::return_type DDSMHardwareInterface::read(
  const rclcpp::Time & /*time*/, const rclcpp::Duration & period)
{
  for (size_t i = 0; i < info_.joints.size(); ++i) {
    int motor_id = joint_to_motor_id_[info_.joints[i].name];
    int rpm = 0;
    uint8_t error = 0;


    if (read_feedback(motor_id, rpm, error)) {
      double velocity_rad_s = (rpm * motor_directions_[motor_id]) * (2.0 * M_PI) / 60.0;
      hw_velocities_[i] = velocity_rad_s;
      hw_positions_[i] += hw_velocities_[i] * period.seconds();
    }
  }
  return hardware_interface::return_type::OK;
}

hardware_interface::return_type DDSMHardwareInterface::write(
  const rclcpp::Time & /*time*/, const rclcpp::Duration & /*period*/)
{
  for (size_t i = 0; i < info_.joints.size(); ++i) {
    int motor_id = joint_to_motor_id_[info_.joints[i].name];

    double trim_factor = 1.0;

    if (motor_id == 1 || motor_id == 2) {
      trim_factor = 0.98; // Adjust this until the robot drives straight
    } else {
      trim_factor = 1.0;  // Keep left side at full speed
    }
    double velocity_rad_s = hw_commands_[i];
    int rpm = static_cast<int>((velocity_rad_s * 60.0 / (2.0 * M_PI)) * trim_factor);

    rpm *= motor_directions_[motor_id];

    rpm = std::clamp(rpm, -rpm_limit_, rpm_limit_);

    auto frame = make_speed_frame(motor_id, rpm);
    send_frame(frame);
    usleep(200);
  }

  return hardware_interface::return_type::OK;
}
bool DDSMHardwareInterface::open_serial_port()
{
  serial_fd_ = open(port_.c_str(), O_RDWR | O_NOCTTY | O_NONBLOCK);
  if (serial_fd_ < 0) return false;

  struct termios tty;
  if (tcgetattr(serial_fd_, &tty) != 0) return false;


  speed_t speed = (baudrate_ == 115200) ? B115200 : B9600;
  cfsetospeed(&tty, speed);
  cfsetispeed(&tty, speed);

  tty.c_cflag = (tty.c_cflag & ~CSIZE) | CS8;
  tty.c_cflag &= ~(PARENB | PARODD | CSTOPB | CRTSCTS);
  tty.c_cflag |= (CLOCAL | CREAD);
  tty.c_iflag &= ~(IXON | IXOFF | IXANY | IGNBRK | ICRNL);
  tty.c_lflag = 0;
  tty.c_oflag = 0;
  tty.c_cc[VMIN] = 0;
  tty.c_cc[VTIME] = 0;

  tcsetattr(serial_fd_, TCSANOW, &tty);
  return true;
}

bool DDSMHardwareInterface::read_feedback(int motor_id, int& rpm_out,
  uint8_t& error_out)
{
  std::lock_guard<std::mutex> lock(serial_mutex_);

  tcflush(serial_fd_, TCIFLUSH);

  auto query = make_query_frame(motor_id);
  if (::write(serial_fd_, query.data(), query.size()) <= 0) return false;


  usleep(1500);
  uint8_t response[10];
  int total_bytes = 0;
  int retries = 0;

  while (total_bytes < 10 && retries < 10) {
    int n = ::read(serial_fd_, response + total_bytes, 10 - total_bytes);
    if (n > 0) {
      total_bytes += n;
    } else {
      usleep(400); // Wait for remaining serial stream
      retries++;
    }
  }


  if (total_bytes != 10) return false;

  std::vector<uint8_t> base9(response, response + 9);
  if (crc8_maxim(base9) != response[9] || response[0] != motor_id) return false;

  rpm_out = s16_from_hi_lo(response[4], response[5]);
  error_out = response[8];
  return true;
}

void DDSMHardwareInterface::close_serial_port() {
  if (serial_fd_ >= 0) { close(serial_fd_); serial_fd_ = -1; }
}

uint8_t DDSMHardwareInterface::crc8_maxim(const std::vector<uint8_t>& data) {
  uint8_t crc = 0x00;
  for (uint8_t byte : data) {
    crc ^= byte;
    for (int i = 0; i < 8; ++i) {
      crc = (crc & 0x01) ? (crc >> 1) ^ 0x8C : (crc >> 1);
    }
  }
  return crc;
}

void DDSMHardwareInterface::split_s16(int16_t value, uint8_t& hi, uint8_t& lo) {
  hi = (value >> 8) & 0xFF; lo = value & 0xFF;
}

int16_t DDSMHardwareInterface::s16_from_hi_lo(uint8_t hi, uint8_t lo) {
  return static_cast<int16_t>((hi << 8) | lo);
}

std::vector<uint8_t> DDSMHardwareInterface::make_speed_frame(int motor_id,
  int rpm) {
  uint8_t hi, lo; split_s16(static_cast<int16_t>(rpm), hi, lo);
  std::vector<uint8_t> f = {
    (uint8_t)motor_id, 0x64, hi, lo, 0, 0, (uint8_t)accel_time_, (uint8_t)brake_, 0};
  f.push_back(crc8_maxim(f));
  return f;
}

std::vector<uint8_t> DDSMHardwareInterface::make_query_frame(int motor_id) {
  std::vector<uint8_t> f = {(uint8_t)motor_id, 0x74, 0, 0, 0, 0, 0, 0, 0};

  f.push_back(crc8_maxim(f));
  return f;
}

bool DDSMHardwareInterface::send_frame(const std::vector<uint8_t>& frame) {
  std::lock_guard<std::mutex> lock(serial_mutex_);
  return (::write(serial_fd_, frame.data(), frame.size()) == (ssize_t)frame.size());
}

bool DDSMHardwareInterface::set_motor_velocity_mode(int motor_id) {
  std::vector<uint8_t> f = {(uint8_t)motor_id, 0xA0, 0, 0, 0, 0, 0, 0, 0, 0x02};
  return send_frame(f);
}

}

PLUGINLIB_EXPORT_CLASS(
  ddsm_hardware::DDSMHardwareInterface,
  hardware_interface::SystemInterface)
