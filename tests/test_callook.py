import json
from unittest.mock import MagicMock

import pytest

from callsignlookuptools import CallookSyncClient, CallsignLookupError


def search(response):
    session = MagicMock()
    result = session.get.return_value.__enter__.return_value
    result.status_code = 200
    result.content = json.dumps(response).encode()
    return CallookSyncClient(session=session).search("w1aw")


def test_multiword_city():
    data = search({
        "current": {"callsign": "W1AW"},
        "address": {"line2": "Salt Lake City, UT 84101"},
    })

    assert data.address.city == "Salt Lake City"
    assert data.address.state == "UT"
    assert data.address.zip == "84101"


@pytest.mark.parametrize("location", [
    {"latitude": "", "longitude": "", "gridsquare": ""},
    {"latitude": None, "longitude": None, "gridsquare": None},
    {"latitude": "41.7", "longitude": ""},
    {"latitude": "", "longitude": "-72.7"},
])
def test_incomplete_location(location):
    data = search({"current": {"callsign": "W1AW"}, "location": location})

    assert data.latlong is None
    assert data.grid is None


def test_zero_coordinates():
    data = search({
        "current": {"callsign": "W1AW"},
        "location": {"latitude": "0", "longitude": "0", "gridsquare": "JJ00"},
    })

    assert data.latlong.lat == 0
    assert data.latlong.long == 0
    assert str(data.grid) == "JJ00"


@pytest.mark.parametrize("response", [
    {"status": "INVALID", "current": {"callsign": "W1AW"}},
    {"status": "VALID", "current": {}},
])
def test_no_data(response):
    with pytest.raises(CallsignLookupError, match="No data found for query W1AW"):
        search(response)
