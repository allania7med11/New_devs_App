"""Client B: "Sometimes we see revenue numbers that belong to another company." """

from tests.conftest import PROPERTIES_URL, SUMMARY_URL

# prop-001 exists for both tenants: Beach House Alpha (A) and Mountain Lodge Beta (B) (seed.sql)
SHARED_PROPERTY = {"property_id": "prop-001"}

CLIENT_A_TOTAL = "2250.00"  # seed.sql: 1250.000 + 333.333 + 333.333 + 333.334
CLIENT_B_TOTAL = "0.00"  # seed.sql: no reservations for tenant-b's prop-001

# seed.sql, ordered by property id
CLIENT_A_PROPERTIES = ["Beach House Alpha", "City Apartment Downtown", "Country Villa Estate"]
CLIENT_B_PROPERTIES = ["Mountain Lodge Beta", "Lakeside Cottage", "Urban Loft Modern"]


# ── Revenue ──────────────────────────────────────────────────────


def test_client_b_gets_its_own_revenue_for_a_shared_property_id(client_a, client_b):
    """Client B: saw revenue that belonged to another company."""
    response_a = client_a.get(SUMMARY_URL, params=SHARED_PROPERTY)
    response_b = client_b.get(SUMMARY_URL, params=SHARED_PROPERTY)

    assert response_a.status_code == 200
    assert response_b.status_code == 200
    assert response_a.json()["total_revenue"] == CLIENT_A_TOTAL
    assert response_b.json()["total_revenue"] == CLIENT_B_TOTAL


def test_cached_revenue_of_client_a_is_not_served_to_client_b(client_a, client_b):
    """Client B: after a refresh, saw numbers cached for another company."""
    client_a.get(SUMMARY_URL, params=SHARED_PROPERTY)

    response_b = client_b.get(SUMMARY_URL, params=SHARED_PROPERTY)
    response_a_again = client_a.get(SUMMARY_URL, params=SHARED_PROPERTY)

    assert response_b.json()["total_revenue"] == CLIENT_B_TOTAL
    assert response_a_again.json()["total_revenue"] == CLIENT_A_TOTAL


def test_user_without_tenant_is_refused(client_without_tenant):
    """Client B: a user with no tenant used to fall into a shared 'default_tenant'."""
    response = client_without_tenant.get(SUMMARY_URL, params=SHARED_PROPERTY)

    assert response.status_code == 403


# ── Property list ────────────────────────────────────────────────


def test_client_a_lists_only_its_own_properties(client_a):
    """Client B: the property list showed other companies' properties."""
    response = client_a.get(PROPERTIES_URL)

    assert response.status_code == 200
    assert [p["name"] for p in response.json()] == CLIENT_A_PROPERTIES


def test_client_b_lists_only_its_own_properties(client_b):
    """Client B: the property list showed other companies' properties."""
    response = client_b.get(PROPERTIES_URL)

    assert response.status_code == 200
    assert [p["name"] for p in response.json()] == CLIENT_B_PROPERTIES
