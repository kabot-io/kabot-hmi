import unittest

import state_control_msg_pb2 as pb2
from main import decode_state


class DistanceStateTest(unittest.TestCase):
    def test_independent_readings_and_timestamps(self):
        message = pb2.State()
        expected = {
            'distance_left': (18, 0.25, 101),
            'distance_center': (19, 1.5, 112),
            'distance_right': (20, 2.0, 123),
        }
        for name, (tag, value, stamp) in expected.items():
            self.assertEqual(message.DESCRIPTOR.fields_by_name[name].number, tag)
            reading = getattr(message, name)
            reading.state = value
            reading.header.stamp = stamp

        state = decode_state(message.SerializeToString())
        for name, (_, value, stamp) in expected.items():
            self.assertEqual(getattr(state, name), value)
            self.assertEqual(getattr(state.stamps, name), stamp)
        self.assertFalse(hasattr(state, 'distance'))
        self.assertFalse(hasattr(state.stamps, 'distance'))

    def test_absent_sensors_have_no_timestamp(self):
        message = pb2.State()
        message.distance_center.state = 0.75
        message.distance_center.header.stamp = 42
        state = decode_state(message.SerializeToString())
        self.assertEqual((state.distance_left, state.distance_center, state.distance_right),
                         (0.0, 0.75, 0.0))
        self.assertEqual((state.stamps.distance_left, state.stamps.distance_center,
                          state.stamps.distance_right), (0, 42, 0))