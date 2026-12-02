import pytest

from claude_bridge.convert import content_text, to_conversation


def test_single_user_message_is_passed_as_is():
    conv = to_conversation(
        [{"role": "system", "content": "Be brief."}, {"role": "user", "content": "Hi"}]
    )
    assert conv.system_prompt == "Be brief."
    assert conv.prompt == "Hi"


def test_history_is_replayed_as_a_transcript():
    conv = to_conversation(
        [
            {"role": "user", "content": "What is our VPN?"},
            {"role": "assistant", "content": "WireGuard."},
            {"role": "user", "content": "And the client?"},
        ]
    )
    assert conv.system_prompt is None
    assert "User: What is our VPN?" in conv.prompt
    assert "Assistant: WireGuard." in conv.prompt
    assert conv.prompt.rstrip().endswith("And the client?")


def test_text_parts_are_kept_and_images_dropped():
    parts = [
        {"type": "text", "text": "a"},
        {"type": "image_url", "image_url": {}},
        {"type": "text", "text": "b"},
    ]
    assert content_text(parts) == "a\nb"


def test_last_message_must_be_from_user():
    with pytest.raises(ValueError):
        to_conversation([{"role": "assistant", "content": "x"}])
