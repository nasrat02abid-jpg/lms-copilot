import asyncio

from backend.integrations.moodle import MoodleAdapter

from backend.integrations.base import (
    BaseLMSAdapter,
    LMSConnectionError
)


adapter = MoodleAdapter(
    university_id=1,
    lms_url="https://moodle.example.com/"
)

assert isinstance(adapter, BaseLMSAdapter)
print("Base adapter inheritance: PASSED")

assert adapter.university_id == 1
print("University ID configuration: PASSED")

assert adapter.lms_type == "moodle"
print("Moodle adapter type: PASSED")

assert adapter.lms_url == "https://moodle.example.com"
print("URL normalization: PASSED")

assert adapter.is_connected is False
assert adapter.is_authenticated is False
print("Initial session state: PASSED")


def expect_invalid(label, university_id, url):
    try:
        MoodleAdapter(
            university_id=university_id,
            lms_url=url
        )
    except ValueError:
        print(f"{label}: PASSED")
    else:
        raise AssertionError(f"{label}: FAILED")


expect_invalid(
    "HTTP URL rejection",
    1,
    "http://moodle.example.com"
)

expect_invalid(
    "Invalid university ID rejection",
    0,
    "https://moodle.example.com"
)

expect_invalid(
    "Missing hostname rejection",
    1,
    "https://"
)

expect_invalid(
    "URL credentials rejection",
    1,
    "https://user:password@moodle.example.com"
)

expect_invalid(
    "URL query rejection",
    1,
    "https://moodle.example.com?token=test"
)

expect_invalid(
    "URL fragment rejection",
    1,
    "https://moodle.example.com#section"
)


async def run_async_tests():

    try:
        await adapter.get_courses()
    except LMSConnectionError:
        print("Disconnected course access rejection: PASSED")
    else:
        raise AssertionError("Disconnected access: FAILED")

    try:
        await adapter.authenticate(
            "demo-user",
            "demo-password"
        )
    except LMSConnectionError:
        print("Disconnected authentication rejection: PASSED")
    else:
        raise AssertionError("Authentication guard: FAILED")

    try:
        await adapter.connect()
    except NotImplementedError:
        print("Unimplemented transport protection: PASSED")
    else:
        raise AssertionError("Transport protection: FAILED")

    assert adapter.is_connected is False

    await adapter.disconnect()

    assert adapter.is_connected is False
    assert adapter.is_authenticated is False

    print("Safe disconnect: PASSED")


asyncio.run(run_async_tests())

print("\nAll Moodle foundation tests: PASSED")