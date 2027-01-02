import asyncio

from backend.integrations.blackboard import (
    BlackboardAdapter
)

from backend.integrations.base import (
    BaseLMSAdapter,
    LMSConnectionError
)


adapter = BlackboardAdapter(
    university_id=3,
    lms_url="https://blackboard.example.com/"
)


assert isinstance(adapter, BaseLMSAdapter)
print("Base adapter inheritance: PASSED")

assert adapter.lms_type == "blackboard"
print("Blackboard adapter type: PASSED")

assert adapter.university_id == 3
print("University configuration: PASSED")

assert adapter.lms_url == "https://blackboard.example.com"
print("URL normalization: PASSED")

assert adapter.is_connected is False
assert adapter.is_authenticated is False
print("Initial session state: PASSED")


def expect_invalid(label, university_id, url):

    try:
        BlackboardAdapter(
            university_id=university_id,
            lms_url=url
        )

    except ValueError:
        print(f"{label}: PASSED")

    else:
        raise AssertionError(f"{label}: FAILED")


expect_invalid(
    "Invalid university ID rejection",
    0,
    "https://blackboard.example.com"
)

expect_invalid(
    "HTTP URL rejection",
    3,
    "http://blackboard.example.com"
)

expect_invalid(
    "Missing hostname rejection",
    3,
    "https://"
)

expect_invalid(
    "URL credentials rejection",
    3,
    "https://user:password@blackboard.example.com"
)

expect_invalid(
    "URL query rejection",
    3,
    "https://blackboard.example.com?token=test"
)

expect_invalid(
    "URL fragment rejection",
    3,
    "https://blackboard.example.com#section"
)


async def expect_error(label, error_type, action):

    try:
        await action()

    except error_type:
        print(f"{label}: PASSED")

    else:
        raise AssertionError(f"{label}: FAILED")


async def run_tests():

    await expect_error(
        "Unimplemented transport protection",
        NotImplementedError,
        adapter.connect
    )

    await expect_error(
        "Disconnected authentication rejection",
        LMSConnectionError,
        lambda: adapter.authenticate(
            "demo-student",
            "demo-password"
        )
    )

    await expect_error(
        "Disconnected course access rejection",
        LMSConnectionError,
        adapter.get_courses
    )

    await expect_error(
        "Disconnected assignment access rejection",
        LMSConnectionError,
        lambda: adapter.get_assignments("101")
    )

    await expect_error(
        "Disconnected quiz access rejection",
        LMSConnectionError,
        lambda: adapter.get_quizzes("101")
    )

    await adapter.disconnect()

    assert adapter.is_connected is False
    assert adapter.is_authenticated is False

    print("Safe disconnect: PASSED")


asyncio.run(run_tests())

print("\nAll Blackboard adapter tests: PASSED")