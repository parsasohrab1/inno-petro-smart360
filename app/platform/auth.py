from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from functools import lru_cache
from typing import Any
import jwt
from jwt import PyJWKClient
from fastapi import Depends, Header, HTTPException, status

@dataclass(frozen=True)
class Principal:
    subject: str
    roles: frozenset[str]
    tenants: frozenset[str]
    sites: frozenset[str]

def _csv(value: str | None) -> frozenset[str]:
    return frozenset(x.strip() for x in (value or "").split(",") if x.strip())

@lru_cache(maxsize=16)
def _jwks_client(issuer: str, explicit_jwks_url: str):
    if explicit_jwks_url:
        jwks_url = explicit_jwks_url
    else:
        discovery_url = issuer.rstrip("/") + "/.well-known/openid-configuration"
        request = urllib.request.Request(discovery_url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(request, timeout=10) as response:
            metadata = json.load(response)
        jwks_url = metadata.get("jwks_uri")
        if not jwks_url:
            raise ValueError("OIDC discovery document has no jwks_uri")
    return PyJWKClient(jwks_url, cache_jwk_set=True, lifespan=300)

def get_principal(
    authorization: str | None = Header(default=None),
    x_test_user: str | None = Header(default=None),
    x_test_roles: str | None = Header(default=None),
    x_test_tenants: str | None = Header(default=None),
    x_test_sites: str | None = Header(default=None),
) -> Principal:
    # Header-based identity is intentionally available only to automated tests.
    if os.getenv("APP_ENV", "").lower() == "test" and x_test_user:
        return Principal(x_test_user, _csv(x_test_roles), _csv(x_test_tenants), _csv(x_test_sites))
    issuer = os.getenv("OIDC_ISSUER", "").rstrip("/")
    audience = os.getenv("OIDC_AUDIENCE", "")
    if not issuer or not audience or not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Valid OIDC bearer token required")
    token = authorization.split(" ", 1)[1].strip()
    try:
        client = _jwks_client(issuer, os.getenv("OIDC_JWKS_URL", ""))
        signing_key = client.get_signing_key_from_jwt(token).key
        claims: dict[str, Any] = jwt.decode(
            token, signing_key, algorithms=["RS256", "ES256"],
            audience=audience, issuer=issuer, options={"require": ["exp", "iat", "sub", "iss", "aud"]}
        )
    except Exception as exc:
        raise HTTPException(status_code=401, detail="OIDC token validation failed") from exc
    roles = claims.get("roles", claims.get("groups", []))
    if isinstance(roles, str):
        roles = [roles]
    tenant_claim = claims.get("tenant_ids", claims.get("tenants", []))
    site_claim = claims.get("site_ids", claims.get("sites", []))
    if isinstance(tenant_claim, str):
        tenant_claim = [tenant_claim]
    if isinstance(site_claim, str):
        site_claim = [site_claim]
    return Principal(str(claims["sub"]), frozenset(roles or []),
                     frozenset(tenant_claim or []), frozenset(site_claim or []))

def require_roles(*allowed: str):
    def dependency(principal: Principal = Depends(get_principal)) -> Principal:
        if not principal.roles.intersection(allowed) and "platform_admin" not in principal.roles:
            raise HTTPException(status_code=403, detail="Insufficient role")
        return principal
    return dependency

def require_scope(principal: Principal, tenant_id: str, site_id: str | None = None) -> None:
    if "platform_admin" in principal.roles:
        return
    if tenant_id not in principal.tenants:
        raise HTTPException(status_code=403, detail="Tenant scope denied")
    if site_id and site_id not in principal.sites:
        raise HTTPException(status_code=403, detail="Site scope denied")
