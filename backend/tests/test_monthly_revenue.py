"""Client A: "The revenue numbers don't match our internal records for March." """

from tests.conftest import SUMMARY_URL

PROPERTY_ID = "prop-001"  # Beach House Alpha, Europe/Paris (seed.sql)

# seed.sql: res-tz-1 (1250.000) checks in 2024-02-29 23:30 UTC, already March 1st in Paris,
# plus res-dec-1..3 (333.333 + 333.333 + 333.334) in mid-March
MARCH_2024_TOTAL = "2250.00"
MARCH_2024_BOOKINGS = 4


def test_client_a_sees_march_revenue_in_paris_time(client_a):
    """Client A: March revenue didn't match their records."""
    params = {"property_id": PROPERTY_ID, "month": 3, "year": 2024}

    response = client_a.get(SUMMARY_URL, params=params)

    assert response.status_code == 200
    data = response.json()
    assert data["total_revenue"] == MARCH_2024_TOTAL
    assert data["reservations_count"] == MARCH_2024_BOOKINGS


def test_client_a_february_excludes_the_booking_that_starts_in_paris_march(client_a):
    """Client A: the Feb 29 23:30 UTC booking belongs to March in Paris, not February."""
    params = {"property_id": PROPERTY_ID, "month": 2, "year": 2024}

    response = client_a.get(SUMMARY_URL, params=params)

    assert response.status_code == 200
    data = response.json()
    assert data["total_revenue"] == "0.00"
    assert data["reservations_count"] == 0


def test_month_without_year_is_rejected(client_a):
    """Client A: a month alone must not silently return the all-time total."""
    params = {"property_id": PROPERTY_ID, "month": 3}

    response = client_a.get(SUMMARY_URL, params=params)

    assert response.status_code == 422



def test_cached_all_time_total_is_not_reused_for_a_month(client_a):
    """Client A: after the all-time total is cached, February must still show its own revenue."""
    all_time = client_a.get(SUMMARY_URL, params={"property_id": PROPERTY_ID})
    february = client_a.get(SUMMARY_URL, params={"property_id": PROPERTY_ID, "month": 2, "year": 2024})

    assert all_time.json()["total_revenue"] == MARCH_2024_TOTAL  # every seeded booking is in March
    assert february.json()["total_revenue"] == "0.00"
