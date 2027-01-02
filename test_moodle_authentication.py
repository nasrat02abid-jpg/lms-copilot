import asyncio

from backend.integrations.moodle import MoodleAdapter

from backend.integrations.moodle_transport import (
    MockMoodleTransport
)

from backend.integrations.base import (
    LMSConnectionError,
    LMSAuthenticationError
)


async def run_tests():

    adapter = MoodleAdapter(
        university_id=1,
        lms_url="https://moodle.example.com",
        transport=MockMoodleTransport()
    )

    second_adapter = MoodleAdapter(
        university_id=2,
        lms_url="https://university-b.example.com",
        transport=MockMoodleTransport()
    )

    try:

        await adapter.connect()

        assert adapter.is_connected is True
        print("Mock connection: PASSED")

        assert adapter.is_authenticated is False
        print("Initial authentication state: PASSED")

        try:
            await adapter.get_courses()
        except LMSAuthenticationError:
            print("Unauthenticated access rejection: PASSED")
        else:
            raise AssertionError("Authentication guard failed")

        result = await adapter.authenticate(
            "demo-student",
            "wrong-password"
        )

        assert result is False
        assert adapter.is_authenticated is False
        assert adapter.is_connected is False

        print("Invalid credentials rejection: PASSED")

        await adapter.connect()

        result = await adapter.authenticate(
            "demo-student",
            "demo-password"
        )

        assert result is True
        assert adapter.is_authenticated is True

        print("Valid credentials authentication: PASSED")

        await second_adapter.connect()

        assert second_adapter.is_authenticated is False
        assert adapter.is_authenticated is True

        print("Separate adapter session isolation: PASSED")

        result = await adapter.authenticate(
            "demo-student",
            "wrong-password"
        )

        assert result is False
        assert adapter.is_authenticated is False

        print("Failed reauthentication clears session: PASSED")

        await adapter.connect()

        result = await adapter.authenticate("", "")

        assert result is False
        assert adapter.is_authenticated is False

        print("Empty credentials rejection: PASSED")

        await adapter.connect()

        result = await adapter.authenticate(
            "demo-student",
            "demo-password"
        )

        assert result is True

        await adapter.disconnect()

        assert adapter.is_connected is False
        assert adapter.is_authenticated is False

        print("Session cleanup: PASSED")

        try:
            await adapter.get_courses()
        except LMSConnectionError:
            print("Disconnected session access rejection: PASSED")
        else:
            raise AssertionError("Disconnected access failed")

        assert second_adapter.is_connected is True

        print("Independent connection state: PASSED")

    finally:
        await adapter.disconnect()
        await second_adapter.disconnect()


asyncio.run(run_tests())

print("\nAll Moodle authentication tests: PASSED")