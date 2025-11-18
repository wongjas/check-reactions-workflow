import logging

from slack_bolt import Complete, Fail
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError


def handle_check_reactions(
    inputs: dict,
    client: WebClient,
    complete: Complete,
    fail: Fail,
    logger: logging.Logger,
):
    """
    Checks the last 100 messages in a channel for green checkmark emoji reactions.
    Returns a list of messages without the green checkmark.
    """
    channel_id = inputs["channel_id"]
    message_limit = 100

    try:
        logger.info(
            f"Checking last {message_limit} messages in channel {channel_id} for green checkmark reactions"
        )

        # Retrieve messages from the channel
        response = client.conversations_history(
            channel=channel_id, limit=message_limit
        )

        messages = response.get("messages", [])
        messages_without_checkmark = []

        # The green checkmark emoji in Slack is called "white_check_mark"
        checkmark_emoji = "white_check_mark"

        logger.info(f"Retrieved {len(messages)} total messages from channel")

        checked_count = 0
        skipped_thread = 0

        for message in messages:
            # Skip threaded replies - only check main channel messages
            if message.get("thread_ts") and message.get("thread_ts") != message.get("ts"):
                skipped_thread += 1
                logger.debug(f"Skipping thread reply: {message.get('ts')}")
                continue

            checked_count += 1

            msg_ts = message.get("ts", "")

            # Check if the message has the green checkmark reaction using reactions.get API
            has_checkmark = False
            try:
                reactions_response = client.reactions_get(
                    channel=channel_id,
                    timestamp=msg_ts,
                    full=True
                )

                reactions_on_msg = reactions_response.get("message", {}).get("reactions", [])
                logger.debug(f"Message {msg_ts} has reactions: {[r.get('name') for r in reactions_on_msg]}")

                for reaction in reactions_on_msg:
                    if reaction["name"] == checkmark_emoji:
                        has_checkmark = True
                        logger.debug(f"Message {msg_ts} HAS checkmark")
                        break

            except SlackApiError as e:
                # If reactions.get fails, fall back to checking message reactions field
                logger.warning(f"reactions.get failed for message {msg_ts}: {e.response.get('error', 'unknown')}")
                reactions_on_msg = message.get("reactions", [])
                for reaction in reactions_on_msg:
                    if reaction["name"] == checkmark_emoji:
                        has_checkmark = True
                        break

            # If no checkmark found, add to list
            if not has_checkmark:
                logger.info(f"Message {msg_ts} is MISSING checkmark")
                msg_text = message.get("text", "")
                user_id = message.get("user", "Unknown")

                # Create a permalink to the message
                try:
                    permalink_response = client.chat_getPermalink(
                        channel=channel_id, message_ts=msg_ts
                    )
                    permalink = permalink_response.get("permalink", "")
                except SlackApiError:
                    permalink = ""

                messages_without_checkmark.append(
                    {
                        "text": msg_text,
                        "user": user_id,
                        "timestamp": msg_ts,
                        "permalink": permalink,
                    }
                )

        # Format the results
        logger.info(f"Checked {checked_count} messages (skipped {skipped_thread} thread replies)")
        logger.info(f"Found {len(messages_without_checkmark)} messages without checkmark")

        # Build a simple list of message links
        message_links = []
        for msg in messages_without_checkmark:
            if msg["permalink"]:
                message_links.append(msg["permalink"])
            else:
                logger.warning(f"Message {msg['timestamp']} has no permalink")

        message_count = len(message_links)

        if message_count == 0:
            message_list = f"✅ All messages in #{channel_id} have the green checkmark!"
        else:
            message_list = "\n".join(message_links)

        # Complete the workflow step with outputs
        complete(
            outputs={
                "message_count": message_count,
                "message_list": message_list,
            }
        )

        logger.info("Successfully completed check_reactions step")

    except SlackApiError as e:
        logger.exception(e)
        fail(f"Failed to retrieve messages: {e.response['error']}")
    except Exception as e:
        logger.exception(e)
        fail(f"Failed to complete the step: {e}")
