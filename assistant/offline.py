from assistant.cache import load_cache


def get_offline_activities():
    cached = load_cache()

    if cached is None:
        print("\nNo cached LMS data available.")
        return None

    print("\n======================================")
    print("           OFFLINE MODE")
    print("======================================")
    print("Using previously saved LMS data.")
    print("Information may be outdated.")
    print("Last sync:", cached.get("last_sync"))
    print("Activities:", len(cached["activities"]))

    return cached["activities"]
