"""Reference authenticated-link primitives for the swarm contract.

This is an HMAC-SHA256 reference stand-in over public test material. It is NOT
validated cryptography, it is not a production key-management scheme, and it
makes no hardware secure-boot claim. The real link remains an external action.
"""

from __future__ import annotations

import hashlib
import hmac
from collections.abc import Mapping
from dataclasses import dataclass

AUTH_ALGORITHM = "HMAC-SHA256-REFERENCE"
CRYPTO_VALIDATION = False


@dataclass(frozen=True)
class AuthTag:
    """Detached reference authentication tag."""

    key_id: str
    tag: str
    alg: str = AUTH_ALGORITHM

    def as_dict(self) -> dict[str, str]:
        return {"alg": self.alg, "key_id": self.key_id, "tag": self.tag}

    @classmethod
    def from_dict(cls, data: Mapping[str, object]) -> AuthTag:
        return cls(
            key_id=str(data["key_id"]),
            tag=str(data["tag"]),
            alg=str(data.get("alg", AUTH_ALGORITHM)),
        )


class ReferenceSigner:
    """Deterministic HMAC-SHA256 signer for one key."""

    def __init__(self, key_id: str, secret: bytes) -> None:
        if not key_id:
            raise ValueError("key_id must be non-empty")
        if not secret:
            raise ValueError("secret must be non-empty")
        self._key_id = key_id
        self._secret = bytes(secret)

    @property
    def key_id(self) -> str:
        return self._key_id

    def sign(self, payload: bytes) -> AuthTag:
        tag = hmac.new(self._secret, payload, hashlib.sha256).hexdigest()
        return AuthTag(key_id=self._key_id, tag=tag)


class ReferenceVerifier:
    """Verify reference tags against a key ring."""

    def __init__(self, keys: Mapping[str, bytes]) -> None:
        if not keys:
            raise ValueError("key ring must not be empty")
        self._keys = {key_id: bytes(secret) for key_id, secret in keys.items()}

    def verify(self, payload: bytes, tag: AuthTag) -> bool:
        if tag.alg != AUTH_ALGORITHM:
            return False
        secret = self._keys.get(tag.key_id)
        if secret is None:
            return False
        expected = hmac.new(secret, payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, tag.tag)
