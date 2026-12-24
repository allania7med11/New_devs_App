"""Finance: "Some revenue totals seem slightly off by a few cents." """

import os
from typing import Iterator

import psycopg2
import pytest

from tests.conftest import SUMMARY_URL

# seed.sql, tenant-a prop-001, all time: 1250.000 + 333.333 + 333.333 + 333.334
SUB_CENT_TOTAL = "2250.00"

# seed.sql, tenant-a prop-002, March 2024: 1250.00 + 1475.50 + 1199.25 + 1050.75
PROP_002_MARCH_2024_TOTAL = "4975.50"

# 2.675 is stored as a float just below 2.675, so float rounding gives 2.67 (Python docs, round()).
# Beach House Alpha has no bookings in January 2024 (seed.sql), so this booking is the month's only one.
ROUNDING_AMOUNT = "2.675"
ROUNDING_TOTAL = "2.68"


@pytest.fixture()
def booking_of_2_675_in_january() -> Iterator[None]:
    """Client A gets one 2.675 booking on Beach House Alpha in January 2024; it's removed after the test."""
    db = psycopg2.connect(os.environ["DATABASE_URL"])
    with db, db.cursor() as cursor:
        cursor.execute(
            "INSERT INTO reservations (id, property_id, tenant_id, check_in_date, check_out_date, total_amount)"
            " VALUES ('res-test-rounding', 'prop-001', 'tenant-a', '2024-01-10 12:00+00', '2024-01-12 10:00+00', %s)",
            (ROUNDING_AMOUNT,),
        )
    yield
    with db, db.cursor() as cursor:
        cursor.execute("DELETE FROM reservations WHERE id = 'res-test-rounding'")
    db.close()


def test_revenue_from_sub_cent_amounts_is_an_exact_decimal_string(client_a):
    """Finance: totals built from sub-cent amounts must come out exact, to the cent."""
    params = {"property_id": "prop-001"}

    response = client_a.get(SUMMARY_URL, params=params)

    assert response.status_code == 200
    assert response.json()["total_revenue"] == SUB_CENT_TOTAL


def test_revenue_is_sent_with_two_decimals(client_a):
    """Finance: 4975.5 must reach the dashboard as the string "4975.50", not a float."""
    params = {"property_id": "prop-002", "month": 3, "year": 2024}

    response = client_a.get(SUMMARY_URL, params=params)

    assert response.status_code == 200
    assert response.json()["total_revenue"] == PROP_002_MARCH_2024_TOTAL


def test_half_cent_rounds_up_like_finance_expects(client_a, booking_of_2_675_in_january):
    """Finance: a 2.675 booking must show as 2.68; float rounding would give 2.67."""
    params = {"property_id": "prop-001", "month": 1, "year": 2024}

    response = client_a.get(SUMMARY_URL, params=params)

    assert response.status_code == 200
    assert response.json()["total_revenue"] == ROUNDING_TOTAL
