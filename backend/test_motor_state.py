import unittest

import state_control_msg_pb2 as pb2
from main import decode_state
from models import Vector2


class MotorStateTest(unittest.TestCase):
    def test_signed_vectors_and_independent_timestamps(self):
        message = pb2.State()
        message.motor_position.state.CopyFrom(pb2.Vector2(x=12.5, y=-2.25))
        message.motor_position.header.stamp = 240
        message.motor_velocity.state.CopyFrom(pb2.Vector2(x=-0.5, y=3.25))
        message.motor_velocity.header.stamp = 200
        state = decode_state(message.SerializeToString())
        self.assertEqual(state.motor_position, Vector2(12.5, -2.25))
        self.assertEqual(state.motor_velocity, Vector2(-0.5, 3.25))
        self.assertEqual(state.stamps.motor_position, 240)
        self.assertEqual(state.stamps.motor_velocity, 200)

    def test_missing_vectors_are_not_stationary_measurements(self):
        message = pb2.State()
        self.assertIsNone(decode_state(message.SerializeToString()).motor_position)
        message.motor_position.state.SetInParent()
        state = decode_state(message.SerializeToString())
        self.assertEqual(state.motor_position, Vector2(0, 0))
        self.assertIsNone(state.motor_velocity)
        message.motor_velocity.state.SetInParent()
        self.assertEqual(decode_state(message.SerializeToString()).motor_velocity, Vector2(0, 0))