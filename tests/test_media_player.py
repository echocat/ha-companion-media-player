"""Regression tests for media session timing."""

import unittest
from unittest.mock import Mock

from homeassistant.core import State

from custom_components.companion_media_player.media_player import MediaPlayer


class MediaPlayerTimingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.sensor_id = "sensor.phone_media_session"
        self.player = MediaPlayer(
            hass=Mock(),
            config_entry=Mock(),
            device=Mock(id="phone", name="Test phone", name_by_user=None),
            media_session_entity_id=self.sensor_id,
        )

    def test_idle_session_timing_attributes(self) -> None:
        session_attrs = {
            "media_id_com.example.player": "track",
            "playback_state_com.example.player": "idle",
            "title_com.example.player": "Test track",
            "artist_com.example.player": None,
            "album_com.example.player": None,
        }
        duration = "duration_com.example.player"
        position = "playback_position_com.example.player"
        cases = (
            ("null duration", {duration: None, position: 0}, None, 0),
            ("invalid position", {duration: "1250", position: "unknown"}, 1.25, None),
            ("missing timings", {}, None, None),
            ("known timings", {duration: 1250, position: 500}, 1.25, 0.5),
        )
        for label, timing_attrs, expected_duration, expected_position in cases:
            with self.subTest(label=label):
                self.player._sessions.update_from_sensor(
                    State(self.sensor_id, "idle", session_attrs | timing_attrs)
                )
                attrs = self.player.state_attributes
                self.assertEqual(self.player.media_duration, expected_duration)
                self.assertEqual(self.player.media_position, expected_position)
                self.assertEqual("media_duration" in attrs, expected_duration is not None)
                self.assertEqual("media_position" in attrs, expected_position is not None)

    def test_no_session(self) -> None:
        self.assertIsNone(self.player.media_duration)
        self.assertIsNone(self.player.media_position)
