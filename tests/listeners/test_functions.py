import logging
from unittest.mock import Mock

from slack_bolt import Complete, Fail
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

from listeners.functions import handle_check_reactions

test_logger = logging.getLogger(__name__)


class TestHandleCheckReactions:
    def setup_method(self):
        self.fake_client = Mock(WebClient)
        self.fake_complete = Mock(Complete)
        self.fake_fail = Mock(Fail)
        self.fake_inputs = {
            "channel_id": "C1234567890",
        }

    def test_handle_check_reactions_all_have_checkmark(self):
        # Mock response with messages that all have checkmarks
        self.fake_client.conversations_history.return_value = {
            "messages": [
                {
                    "type": "message",
                    "user": "U111",
                    "text": "Message 1",
                    "ts": "1234567890.123456",
                    "reactions": [{"name": "white_check_mark", "count": 1, "users": ["U222"]}],
                },
                {
                    "type": "message",
                    "user": "U222",
                    "text": "Message 2",
                    "ts": "1234567891.123456",
                    "reactions": [{"name": "white_check_mark", "count": 1, "users": ["U111"]}],
                },
            ]
        }
        # Mock reactions.get to return messages with checkmarks
        self.fake_client.reactions_get.return_value = {
            "message": {
                "reactions": [{"name": "white_check_mark", "count": 1, "users": ["U222"]}]
            }
        }

        handle_check_reactions(
            inputs=self.fake_inputs,
            client=self.fake_client,
            complete=self.fake_complete,
            fail=self.fake_fail,
            logger=test_logger,
        )

        self.fake_fail.assert_not_called()
        self.fake_complete.assert_called_once()

        # Check that output indicates 0 messages without checkmark
        kwargs = self.fake_complete.call_args.kwargs
        assert kwargs["outputs"]["message_count"] == 0

    def test_handle_check_reactions_some_missing_checkmark(self):
        # Mock response with mixed messages
        self.fake_client.conversations_history.return_value = {
            "messages": [
                {
                    "type": "message",
                    "user": "U111",
                    "text": "Message with checkmark",
                    "ts": "1234567890.123456",
                    "reactions": [{"name": "white_check_mark", "count": 1, "users": ["U222"]}],
                },
                {
                    "type": "message",
                    "user": "U222",
                    "text": "Message without checkmark",
                    "ts": "1234567891.123456",
                },
                {
                    "type": "message",
                    "user": "U333",
                    "text": "Another message without checkmark",
                    "ts": "1234567892.123456",
                    "reactions": [{"name": "thumbsup", "count": 1, "users": ["U111"]}],
                },
            ]
        }
        # Mock reactions.get to return different reactions per message
        def reactions_get_side_effect(channel, timestamp, full):
            if timestamp == "1234567890.123456":
                return {"message": {"reactions": [{"name": "white_check_mark"}]}}
            elif timestamp == "1234567891.123456":
                return {"message": {"reactions": []}}
            else:
                return {"message": {"reactions": [{"name": "thumbsup"}]}}

        self.fake_client.reactions_get.side_effect = reactions_get_side_effect
        self.fake_client.chat_getPermalink.return_value = {
            "permalink": "https://example.slack.com/archives/C1234/p1234567891123456"
        }

        handle_check_reactions(
            inputs=self.fake_inputs,
            client=self.fake_client,
            complete=self.fake_complete,
            fail=self.fake_fail,
            logger=test_logger,
        )

        self.fake_fail.assert_not_called()
        self.fake_complete.assert_called_once()

        # Check that output indicates 2 messages without checkmark
        kwargs = self.fake_complete.call_args.kwargs
        assert kwargs["outputs"]["message_count"] == 2

    def test_handle_check_reactions_includes_bot_messages(self):
        # Bot messages should now be included in the check
        self.fake_client.conversations_history.return_value = {
            "messages": [
                {
                    "type": "message",
                    "subtype": "bot_message",
                    "user": "B111",
                    "text": "Bot message",
                    "ts": "1234567890.123456",
                },
                {
                    "type": "message",
                    "user": "U222",
                    "text": "User message without checkmark",
                    "ts": "1234567891.123456",
                },
            ]
        }
        self.fake_client.reactions_get.return_value = {
            "message": {"reactions": []}
        }
        self.fake_client.chat_getPermalink.return_value = {
            "permalink": "https://example.slack.com/archives/C1234/p1234567891123456"
        }

        handle_check_reactions(
            inputs=self.fake_inputs,
            client=self.fake_client,
            complete=self.fake_complete,
            fail=self.fake_fail,
            logger=test_logger,
        )

        # Should count both bot message and user message
        kwargs = self.fake_complete.call_args.kwargs
        assert kwargs["outputs"]["message_count"] == 2

    def test_handle_check_reactions_api_error(self):
        # Mock API error
        error_response = {"error": "channel_not_found"}
        self.fake_client.conversations_history.side_effect = SlackApiError(
            "test error", response=error_response
        )

        handle_check_reactions(
            inputs=self.fake_inputs,
            client=self.fake_client,
            complete=self.fake_complete,
            fail=self.fake_fail,
            logger=test_logger,
        )

        self.fake_fail.assert_called_once()
        self.fake_complete.assert_not_called()

    def test_handle_check_reactions_uses_fixed_limit(self):
        # Test that we always check exactly 100 messages
        self.fake_client.conversations_history.return_value = {"messages": []}

        handle_check_reactions(
            inputs=self.fake_inputs,
            client=self.fake_client,
            complete=self.fake_complete,
            fail=self.fake_fail,
            logger=test_logger,
        )

        # Should always be 100
        call_kwargs = self.fake_client.conversations_history.call_args.kwargs
        assert call_kwargs["limit"] == 100

    def test_handle_check_reactions_skip_thread_replies(self):
        # Test that threaded replies are skipped
        self.fake_client.conversations_history.return_value = {
            "messages": [
                {
                    "type": "message",
                    "user": "U111",
                    "text": "Main channel message without checkmark",
                    "ts": "1234567890.123456",
                },
                {
                    "type": "message",
                    "user": "U222",
                    "text": "Thread reply without checkmark",
                    "ts": "1234567891.123456",
                    "thread_ts": "1234567890.123456",  # This is a reply
                },
                {
                    "type": "message",
                    "user": "U333",
                    "text": "Thread parent without checkmark",
                    "ts": "1234567892.123456",
                    "thread_ts": "1234567892.123456",  # Parent of thread (ts == thread_ts)
                },
            ]
        }
        self.fake_client.reactions_get.return_value = {
            "message": {"reactions": []}
        }
        self.fake_client.chat_getPermalink.return_value = {
            "permalink": "https://example.slack.com/archives/C1234/p1234567890123456"
        }

        handle_check_reactions(
            inputs=self.fake_inputs,
            client=self.fake_client,
            complete=self.fake_complete,
            fail=self.fake_fail,
            logger=test_logger,
        )

        # Should count 2 messages: the main message and the thread parent, but NOT the reply
        kwargs = self.fake_complete.call_args.kwargs
        assert kwargs["outputs"]["message_count"] == 2
