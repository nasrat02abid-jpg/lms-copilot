import asyncio

from backend.integrations.canvas import CanvasAdapter

from backend.integrations.base import (
    BaseLMSAdapter,
    LMSConnectionError
)


adapter = CanvasAdapter(
    university_id=2,
    lms_url="https://canvas.example.com/"
)


assert isinstance(adapter, BaseLMSAdapter)
print("Base adapter inheritance: PASSED")

assert adapter.lms_type == "canvas"
print("Canvas adapter type: PASSED")

assert adapter.university_id == 2
print("University configuration: PASSED")

assert adapter.lms_url == "https://canvas.example.com"
print("URL normalization: PASSED")

assert adapter.is_connected is False
assert adapter.is_authenticated is False
print("Initial session state: PASSED")


def expect_invalid(label, university_id, url):

    try:
        CanvasAdapter(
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
    "https://canvas.example.com"
)

expect_invalid(
    "HTTP URL rejection",
    2,
    "http://canvas.example.com"
)

expect_invalid(
    "Missing hostname rejection",
    2,
    "https://"
)

expect_invalid(
    "URL credentials rejection",
    2,
    "https://user:password@canvas.example.com"
)

expect_invalid(
    "URL query rejection",
    2,
    "https://canvas.example.com?token=test"
)

expect_invalid(
    "URL fragment rejection",
    2,
    "https://canvas.example.com#section"
)


async def run_tests():

    try:
        await adapter.connect()

    except NotImplementedError:
        print("Unimplemented transport protection: PASSED")

    else:
        raise AssertionError(
            "Unimplemented connection accepted."
        )

    try:
        await adapter.authenticate(
            "demo-student",
            "demo-password"
        )

    except LMSConnectionError:
        print("Disconnected authentication rejection: PASSED")

    else:
        raise AssertionError(
            "Disconnected authentication accepted."
        )

    try:
        await adapter.get_courses()

    except LMSConnectionError:
        print("Disconnected course access rejection: PASSED")

    else:
        raise AssertionError(
            "Disconnected course access accepted."
        )

    try:
        await adapter.get_assignments("101")

    except LMSConnectionError:
        print("Disconnected assignment access rejection: PASSED")

    else:
        raise AssertionError(
            "Disconnected assignment access accepted."
        )

    try:
        await adapter.get_quizzes("101")

    except LMSConnectionError:
        print("Disconnected quiz access rejection: PASSED")

    else:
        raise AssertionError(
            "Disconnected quiz access accepted."
        )

    await adapter.disconnect()

    assert adapter.is_connected is False
    assert adapter.is_authenticated is False

    print("Safe disconnect: PASSED")


asyncio.run(run_tests())

print("\nAll Canvas adapter tests: PASSED")