import asyncio

from backend.integrations.custom_lms import (
    CustomLMSAdapter
)

from backend.integrations.base import (
    BaseLMSAdapter,
    LMSConnectionError
)


adapter = CustomLMSAdapter(
    university_id=4,
    lms_url="https://lms.example.com/"
)


assert isinstance(adapter, BaseLMSAdapter)
print("Base adapter inheritance: PASSED")

assert adapter.lms_type == "custom"
print("Custom LMS adapter type: PASSED")

assert adapter.university_id == 4
print("University configuration: PASSED")

assert adapter.lms_url == "https://lms.example.com"
print("URL normalization: PASSED")

assert adapter.is_connected is False
assert adapter.is_authenticated is False
print("Initial session state: PASSED")


def expect_invalid(label, university_id, url):

    try:
        CustomLMSAdapter(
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
    "https://lms.example.com"
)

expect_invalid(
    "HTTP URL rejection",
    4,
    "http://lms.example.com"
)

expect_invalid(
    "Missing hostname rejection",
    4,
    "https://"
)

expect_invalid(
    "URL credentials rejection",
    4,
    "https://user:password@lms.example.com"
)

expect_invalid(
    "URL query rejection",
    4,
    "https://lms.example.com?token=test"
)

expect_invalid(
    "URL fragment rejection",
    4,
    "https://lms.example.com#section"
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

print("\nAll Custom LMS adapter tests: PASSED")