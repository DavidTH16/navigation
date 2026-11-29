#include <functional>
#include <memory>

#include "geometry_msgs/msg/point_stamped.hpp"
#include "nav2_msgs/action/navigate_to_pose.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"

class NavToPoseActionClient : public rclcpp::Node {
private:
  using NavigateToPose = nav2_msgs::action::NavigateToPose;
  using GoalHandleNav = rclcpp_action::ClientGoalHandle<NavigateToPose>;

  bool goal_in_progress_ =
      false; // to know if the system is proessing a current coordi.

  rclcpp_action::Client<NavigateToPose>::SharedPtr action_client_;
  rclcpp::Subscription<geometry_msgs::msg::PointStamped>::SharedPtr
      subscriber_publish_point_;

public:
  NavToPoseActionClient() : Node("nav_to_pose_action_client") {
    // 1. Define the subscriber (added ::SharedPtr)
    subscriber_publish_point_ =
        this->create_subscription<geometry_msgs::msg::PointStamped>(
            "/clicked_point", 10,
            std::bind(&NavToPoseActionClient::point_callback, this,
                      std::placeholders::_1));

    // 2. Define the action client using rclcpp_action::create_client
    action_client_ =
        rclcpp_action::create_client<NavigateToPose>(this, "/navigate_to_pose");

    RCLCPP_INFO(this->get_logger(), "Navigation client started...");
    RCLCPP_INFO(this->get_logger(),
                "Select a point in RViz using 'Publish Point'");
  }

private:
  // Callback triggered when a point is clicked in RViz
  void point_callback(const geometry_msgs::msg::PointStamped::SharedPtr msg) {
    if (goal_in_progress_) {
      RCLCPP_WARN(this->get_logger(),
                  "A navigation goal is already in progress. Ignoring click.");
      return;
    }

    RCLCPP_INFO(this->get_logger(),
                "Received point in frame [%s]: X=%.2f | Y=%.2f",
                msg->header.frame_id.c_str(), msg->point.x, msg->point.y);

    send_goal(msg->point.x, msg->point.y);
  }

  // Method to construct and dispatch the action goal
  void send_goal(const double x, const double y) {
    if (!action_client_->wait_for_action_server(std::chrono::seconds(5))) {
      RCLCPP_ERROR(
          this->get_logger(),
          "Action server /navigate_to_pose not available after waiting.");
      return;
    }

    auto goal_msg = NavigateToPose::Goal();
    goal_msg.pose.header.frame_id = "map";
    goal_msg.pose.header.stamp = this->now();

    goal_msg.pose.pose.position.x = x;
    goal_msg.pose.pose.position.y = y;
    goal_msg.pose.pose.position.z = 0.0;

    // Identity quaternion (0 rad yaw) - required so Nav2 accepts the pose
    goal_msg.pose.pose.orientation.x = 0.0;
    goal_msg.pose.pose.orientation.y = 0.0;
    goal_msg.pose.pose.orientation.z = 0.0;
    goal_msg.pose.pose.orientation.w = 1.0;

    auto send_goal_options =
        rclcpp_action::Client<NavigateToPose>::SendGoalOptions();

    send_goal_options.goal_response_callback =
        std::bind(&NavToPoseActionClient::goal_response_callback, this,
                  std::placeholders::_1);

    send_goal_options.feedback_callback =
        std::bind(&NavToPoseActionClient::feedback_callback, this,
                  std::placeholders::_1, std::placeholders::_2);

    send_goal_options.result_callback = std::bind(
        &NavToPoseActionClient::result_callback, this, std::placeholders::_1);

    goal_in_progress_ = true;
    RCLCPP_INFO(this->get_logger(), "Sending goal to server: X=%.2f, Y=%.2f", x,
                y);
    action_client_->async_send_goal(goal_msg, send_goal_options);
  }

  // Server acceptance/rejection callback
  void goal_response_callback(const GoalHandleNav::SharedPtr &goal_handle) {
    if (!goal_handle) {
      RCLCPP_ERROR(this->get_logger(), "Goal was rejected by the server.");
      goal_in_progress_ = false; // Unlock so user can click a new point
    } else {
      RCLCPP_INFO(this->get_logger(),
                  "Goal accepted by server, waiting for result...");
    }
  }

  // Periodic feedback callback while navigating
  void feedback_callback(
      GoalHandleNav::SharedPtr,
      const std::shared_ptr<const NavigateToPose::Feedback> feedback) {
    RCLCPP_INFO_THROTTLE(
        this->get_logger(), *this->get_clock(), 2000, // Log every 2 seconds
        "Distance remaining: %.2f m", feedback->distance_remaining);
  }

  // Handle outcome callback
  void result_callback(const GoalHandleNav::WrappedResult &result) {
    goal_in_progress_ = false; // Unlock client regardless of outcome

    switch (result.code) {
    case rclcpp_action::ResultCode::SUCCEEDED:
      RCLCPP_INFO(this->get_logger(), "Goal reached successfully!");
      break;
    case rclcpp_action::ResultCode::ABORTED:
      RCLCPP_ERROR(this->get_logger(), "Goal was aborted by the server.");
      break;
    case rclcpp_action::ResultCode::CANCELED:
      RCLCPP_WARN(this->get_logger(), "Goal was canceled.");
      break;
    default:
      RCLCPP_ERROR(this->get_logger(), "Unknown result code.");
      break;
    }
  }
};

int main(int argc, char **argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<NavToPoseActionClient>());
  rclcpp::shutdown();
  return 0;
}