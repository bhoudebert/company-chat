import asyncio

import pytest
from scope_guard import Filter, OutOfScope, last_text, parse_verdict


def body(text):
    return {"messages": [{"role": "user", "content": text}]}


def guard(verdict):
    f = Filter()
    calls = []

    async def classify(message, previous):
        calls.append(message)
        if isinstance(verdict, Exception):
            raise verdict
        return verdict

    f.classify = classify
    return f, calls


def run(coro):
    return asyncio.run(coro)


def test_deny_list_refuses_without_calling_the_model():
    f, calls = guard(True)
    with pytest.raises(OutOfScope):
        run(f.inlet(body("What can I watch tonight on Netflix?")))
    assert calls == []


def test_classifier_out_of_scope_is_refused():
    f, _ = guard(False)
    with pytest.raises(OutOfScope, match="work-related"):
        run(f.inlet(body("Suggest a fun weekend plan with my kids")))


def test_in_scope_passes_unchanged():
    f, calls = guard(True)
    b = body("How many days of paid leave do I get?")
    assert run(f.inlet(b)) is b
    assert calls == ["How many days of paid leave do I get?"]


def test_classifier_down_fails_open_by_default():
    f, _ = guard(RuntimeError("ollama down"))
    b = body("How do I connect to the VPN?")
    assert run(f.inlet(b)) is b


def test_classifier_down_fails_closed_when_asked():
    f, _ = guard(RuntimeError("ollama down"))
    f.valves.fail_open = False
    with pytest.raises(OutOfScope):
        run(f.inlet(body("How do I connect to the VPN?")))


def test_exempt_role_skips_the_guard():
    f, calls = guard(False)
    f.valves.exempt_roles = "admin"
    b = body("Any movie for tonight?")
    assert run(f.inlet(b, __user__={"role": "admin"})) is b
    assert calls == []


def test_disabled_guard_lets_everything_through():
    f, _ = guard(False)
    f.valves.enabled = False
    b = body("lasagna recipe please")
    assert run(f.inlet(b)) is b


@pytest.mark.parametrize(
    "raw, expected",
    [
        ('{"in_scope": true, "reason": "HR"}', True),
        ('Sure: {"in_scope": false}', False),
        ("no json here", None),
        ('{"in_scope": "yes"}', None),
    ],
)
def test_parse_verdict(raw, expected):
    assert parse_verdict(raw) is expected


def test_last_text_reads_multipart_content():
    messages = [
        {"role": "user", "content": "first"},
        {"role": "assistant", "content": "answer"},
        {"role": "user", "content": [{"type": "text", "text": "second"}]},
    ]
    assert last_text(messages, "user") == "second"
    assert last_text(messages, "assistant") == "answer"
