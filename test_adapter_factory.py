import asyncio

from backend.integrations.factory import LMSAdapterFactory

from backend.integrations.moodle import MoodleAdapter
from backend.integrations.canvas import CanvasAdapter
from backend.integrations.blackboard import BlackboardAdapter
from backend.integrations.custom_lms import CustomLMSAdapter

from backend.integrations.sync import AcademicSyncService

from backend.services.university_config import UniversityConfig


def make_config(lms_type, university_id=1):

    return UniversityConfig(
        university_id=university_id,
        name="Demo University",
        code="DEMO",
        lms_url="https://lms.example.com",
        lms_type=lms_type
    )


adapter_types = {
    "moodle": MoodleAdapter,
    "canvas": CanvasAdapter,
    "blackboard": BlackboardAdapter,
    "custom": CustomLMSAdapter
}


for lms_type, expected_class in adapter_types.items():

    adapter = LMSAdapterFactory.create(
        make_config(lms_type)
    )

    assert isinstance(adapter, expected_class)
    assert adapter.lms_type == lms_type

    print(f"{lms_type.title()} adapter selection: PASSED")


assert set(
    LMSAdapterFactory.get_supported_types()
) == set(adapter_types)

print("Supported LMS types: PASSED")


adapter = LMSAdapterFactory.create(
    make_config(" MOODLE ")
)

assert isinstance(adapter, MoodleAdapter)

print("LMS type normalization: PASSED")


try:

    LMSAdapterFactory.create(
        make_config("unsupported")
    )

except ValueError:

    print("Unsupported LMS rejection: PASSED")

else:

    raise AssertionError(
        "Unsupported LMS type accepted."
    )


try:

    LMSAdapterFactory.create(
        make_config("canvas"),
        mock_mode=True
    )

except ValueError:

    print("Unsupported mock mode rejection: PASSED")

else:

    raise AssertionError(
        "Unsupported mock mode accepted."
    )


first = LMSAdapterFactory.create(
    make_config("moodle", 1),
    mock_mode=True
)

second = LMSAdapterFactory.create(
    make_config("moodle", 2),
    mock_mode=True
)

assert first is not second
assert first.university_id == 1
assert second.university_id == 2

print("Independent adapter instances: PASSED")


async def run_tests():

    default_adapter = LMSAdapterFactory.create(
        make_config("moodle")
    )

    try:

        await default_adapter.connect()

    except NotImplementedError:

        print("Default transport protection: PASSED")

    else:

        raise AssertionError(
            "Unconfigured transport was activated."
        )

    try:

        await first.connect()

        authenticated = await first.authenticate(
            "demo-student",
            "demo-password"
        )

        assert authenticated is True

        assert second.is_connected is False
        assert second.is_authenticated is False

        print("Independent mock sessions: PASSED")

    finally:

        await first.disconnect()
        await second.disconnect()

    service = AcademicSyncService(first)

    snapshot = await service.sync(
        "demo-student",
        "demo-password"
    )

    assert snapshot.university_id == 1
    assert len(snapshot.courses) == 5
    assert len(snapshot.assignments) == 3
    assert len(snapshot.quizzes) == 2

    print("Factory academic sync integration: PASSED")

    assert first.is_connected is False
    assert first.is_authenticated is False

    print("Factory session cleanup: PASSED")


asyncio.run(run_tests())

print("\nAll LMS adapter factory tests: PASSED")