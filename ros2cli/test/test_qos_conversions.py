# Copyright 2019 Amazon.com, Inc. or its affiliates. All rights reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import argparse
from unittest.mock import Mock

import rclpy
from rclpy.duration import Duration

from ros2cli.qos import choose_qos
from ros2cli.qos import qos_profile_from_short_keys


def test_profile_conversion():
    profile = qos_profile_from_short_keys(
        'sensor_data', reliability='reliable', durability='transient_local',
        depth=10, history='keep_last', liveliness='manual_by_topic',
        liveliness_lease_duration_s=10.3)
    assert profile.durability == rclpy.qos.QoSDurabilityPolicy.TRANSIENT_LOCAL
    assert profile.reliability == rclpy.qos.QoSReliabilityPolicy.RELIABLE
    assert profile.depth == 10
    assert profile.history == rclpy.qos.QoSHistoryPolicy.KEEP_LAST
    assert profile.liveliness == rclpy.qos.QoSLivelinessPolicy.MANUAL_BY_TOPIC
    assert profile.liveliness_lease_duration == Duration(seconds=10.3)


def test_choosing_a_qos_keeps_the_shared_preset():
    args = argparse.Namespace(
        qos_profile='sensor_data', qos_reliability=None, qos_durability=None, qos_depth=None,
        qos_history=None, qos_liveliness=None, qos_liveliness_lease_duration_seconds=None)
    reliable = rclpy.qos.QoSReliabilityPolicy.RELIABLE
    best_effort = rclpy.qos.QoSReliabilityPolicy.BEST_EFFORT
    node = Mock()
    node.get_publishers_info_by_topic.return_value = [
        Mock(qos_profile=rclpy.qos.QoSProfile(depth=1, reliability=reliable))]
    assert choose_qos(node, '/reliable', args).reliability == reliable
    # A topic without publishers gets the preset as it is defined.
    node.get_publishers_info_by_topic.return_value = []
    assert choose_qos(node, '/unpublished', args).reliability == best_effort
    assert qos_profile_from_short_keys('sensor_data', reliability='reliable').depth == 5
    assert rclpy.qos.qos_profile_sensor_data.reliability == best_effort
