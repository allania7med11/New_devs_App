"""Privacy: an unknown user must never be given another client's tenant."""

import asyncio

from app.core.tenant_resolver import TenantResolver


def test_unknown_user_gets_no_tenant():
    """An email we don't know resolves to no tenant, not to Client A's."""
    tenant_id = asyncio.run(TenantResolver.resolve_tenant_id(user_id="user-unknown", user_email="stranger@example.com"))

    assert tenant_id is None


def test_known_client_still_gets_its_own_tenant():
    """Client B's email still resolves to tenant-b."""
    tenant_id = asyncio.run(TenantResolver.resolve_tenant_id(user_id="user-b", user_email="ocean@propertyflow.com"))

    assert tenant_id == "tenant-b"
