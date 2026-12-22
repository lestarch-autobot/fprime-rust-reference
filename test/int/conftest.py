""" conftest.py: runs the tests that end the flight software last """


def pytest_collection_modifyitems(items):
    """ Move the tests marked `ends_flight_software` behind all others """
    items.sort(key=lambda item: item.get_closest_marker("ends_flight_software") is not None)
