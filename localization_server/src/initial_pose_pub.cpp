#include "geometry_msgs/msg/point_stamped.hpp"
#include "geometry_msgs/msg/pose_with_covariance_stamped.hpp"
#include "rclcpp/node.hpp"
#include "rclcpp/publisher.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp/subscription.hpp"
#include <memory>

class InitialPosePublisher : public rclcpp::Node {
private:
  rclcpp::Subscription<geometry_msgs::msg::PointStamped>::SharedPtr subscriber_;
  rclcpp::Publisher<geometry_msgs::msg::PoseWithCovarianceStamped>::SharedPtr
      publisher_;

public:
  InitialPosePublisher() : Node("initial_pose_pub_node") {

    subscriber_ = this->create_subscription<geometry_msgs::msg::PointStamped>(
        "/clicked_point", 10,
        std::bind(&InitialPosePublisher::point_callback, this,
                  std::placeholders::_1));

    publisher_ =
        this->create_publisher<geometry_msgs::msg::PoseWithCovarianceStamped>(
            "/initialpose", 10);

    RCLCPP_INFO(this->get_logger(), "Initial pose publisher started. Select a "
                                    "point in RViz using Publish Point.");
  }

private:
  void point_callback(const geometry_msgs::msg::PointStamped::SharedPtr msg) {

    RCLCPP_INFO(this->get_logger(), "Received point: X=%.2f | Y=%.2f |Z=%.2f",
                msg->point.x, msg->point.y, msg->point.z);

    geometry_msgs::msg::PoseWithCovarianceStamped initial_pose;

    initial_pose.header.stamp = this->get_clock()->now();
    initial_pose.header.frame_id = "map";

    // Set initial position
    initial_pose.pose.pose.position.x = msg->point.x;
    initial_pose.pose.pose.position.y = msg->point.y;
    initial_pose.pose.pose.position.z = 0.0;

    // Set orientation (yaw = 0)
    initial_pose.pose.pose.orientation.w = 1.0;

    // Publish the initial pose into the map
    publisher_->publish(initial_pose);

    RCLCPP_INFO(this->get_logger(), "Published initial pose.... ok");
  }
};

int main(int argc, char **argv) {

  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<InitialPosePublisher>());
  rclcpp::shutdown();
  return 0;
}