import os
import hashlib
import json
import uuid
import datetime
import logging
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.exceptions import InvalidSignature
from .cert_manager import CertManager

logger = logging.getLogger(__name__)

# Short-lived TTL for issued workload credentials (15m in production, 60m default)
_ENV_NAME = os.getenv("WALMERKLX_ENV", "").strip().lower()
_IS_PROD_ENV = _ENV_NAME in ("prod", "production") or os.getenv("WALMERKLX_PROD", "").strip().lower() in ("1", "true", "yes", "production")
_DEFAULT_CERT_TTL_MINUTES = min(
    int(os.getenv("WALMERKLX_CERT_TTL_MINUTES", "15" if _IS_PROD_ENV else "60")),
    15 if _IS_PROD_ENV else 1440,
)

_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "..", "walmerklx_decisions.db")

def _init_nonces_db():
    import sqlite3
    try:
        conn = sqlite3.connect(_DB_PATH)
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS used_nonces (
                nonce TEXT PRIMARY KEY,
                expires_at REAL NOT NULL
            )
        """)
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"[Identity] Failed to init nonces DB: {e}")

try:
    _init_nonces_db()
except Exception:
    pass

def _purge_expired_nonces():
    """Remove expired nonces from the replay-protection DB."""
    import time
    import sqlite3
    now = time.time()
    try:
        conn = sqlite3.connect(_DB_PATH)
        conn.execute("DELETE FROM used_nonces WHERE expires_at < ?", (now,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"[Identity] Failed to purge expired nonces: {e}")


def record_nonce(nonce: str, expires_at: float) -> bool:
    """
    Records a nonce as seen. Returns False if the nonce was already seen (replay).
    Call this during capability verification.
    """
    _purge_expired_nonces()
    import sqlite3
    try:
        conn = sqlite3.connect(_DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM used_nonces WHERE nonce=?", (nonce,))
        row = cursor.fetchone()
        if row:
            conn.close()
            return False
        conn.execute("INSERT OR IGNORE INTO used_nonces (nonce, expires_at) VALUES (?, ?)", (nonce, expires_at))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"[Identity] Failed to record nonce: {e}")
        return True


class UsedNoncesMock:
    def clear(self):
        import sqlite3
        try:
            conn = sqlite3.connect(_DB_PATH)
            conn.execute("DELETE FROM used_nonces")
            conn.commit()
            conn.close()
        except Exception:
            pass

_used_nonces = UsedNoncesMock()


class IdentityManager:
    """
    Manages persistent Zero-Trust Identity for a named agent.

    Credentials are stored on disk under `cert_dir/{did}/` so that
    the same DID and keypair are reused across restarts. A fresh identity
    is only created when no existing credential is found for the given name.

    Methods:
        sign_payload()       – RSA-PSS sign a canonical JSON payload.
        verify_signature()   – Verify a payload signature against a trusted cert.
        rotate_credentials() – Issue a new short-lived cert and persist it.
    """

    def __init__(self, name: str, cert_manager: CertManager, cert_dir: str = "certs"):
        self.name = name
        self.cert_manager = cert_manager
        self.cert_dir = cert_dir

        # SPIFFE/SPIRE mode keeps short-lived private keys strictly in memory (never written to disk)
        self._is_spiffe_mode = hasattr(cert_manager, "x509_source") or hasattr(cert_manager, "register_rotation_callback")
        agent_dir = os.path.join(cert_dir, _safe_dirname(name))
        did_path = os.path.join(agent_dir, "did.txt")
        key_path = os.path.join(agent_dir, "agent_key.pem")
        cert_path = os.path.join(agent_dir, "agent_cert.pem")

        if self._is_spiffe_mode:
            creds = self.cert_manager.issue_workload_cert(name, ttl_minutes=_DEFAULT_CERT_TTL_MINUTES)
            self.private_key = creds["private_key"]
            self.cert = creds["cert"]
            self.cert_pem = creds["cert_pem"]
            self.spiffe_id = creds.get("spiffe_id")
            self.did = self.spiffe_id or f"did:walmerklx:{uuid.uuid4().hex}"
            logger.info(f"[Identity] Initialized ephemeral in-memory SPIFFE identity for '{name}': {self.did}")
        elif (
            os.path.exists(did_path)
            and os.path.exists(key_path)
            and os.path.exists(cert_path)
        ):
            # Load existing development identity
            with open(did_path, "r") as f:
                self.did = f.read().strip()
            self.spiffe_id = None
            with open(key_path, "rb") as f:
                self.private_key = serialization.load_pem_private_key(f.read(), password=None)
            with open(cert_path, "rb") as f:
                from cryptography import x509 as _x509
                cert_bytes = f.read()
                self.cert = _x509.load_pem_x509_certificate(cert_bytes)
                self.cert_pem = cert_bytes.decode("utf-8")
            
            # If existing cert is expired or untrusted by current CA, automatically rotate
            if not self.cert_manager.verify_cert(self.cert_pem):
                logger.info(f"[Identity] Existing cert for '{name}' invalid/expired; rotating...")
                self.rotate_credentials()
            else:
                logger.info(f"[Identity] Loaded existing identity for '{name}': {self.did}")
        else:
            # Generate new development identity and persist it
            os.makedirs(agent_dir, exist_ok=True)
            self.did = f"did:walmerklx:{uuid.uuid4().hex}"
            self.spiffe_id = None
            creds = self.cert_manager.issue_workload_cert(self.did, ttl_minutes=_DEFAULT_CERT_TTL_MINUTES)
            self.private_key = creds["private_key"]
            self.cert = creds["cert"]
            self.cert_pem = creds["cert_pem"]

            with open(did_path, "w") as f:
                f.write(self.did)
            with open(key_path, "wb") as f:
                f.write(self.private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.TraditionalOpenSSL,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            with open(cert_path, "w") as f:
                f.write(self.cert_pem)
            logger.info(f"[Identity] Created new identity for '{name}': {self.did}")

        # Wire automated rotation listener if supported by cert_manager (e.g. SPIFFE Workload API)
        register_cb = getattr(self.cert_manager, "register_rotation_callback", None)
        if callable(register_cb):
            def _on_spiffe_rotation(new_creds: dict):
                self.private_key = new_creds["private_key"]
                self.cert = new_creds["cert"]
                self.cert_pem = new_creds["cert_pem"]
                logger.info(f"[Identity] In-memory credentials for '{self.name}' synchronized from SPIRE rotation stream.")
            register_cb(_on_spiffe_rotation)

    def rotate_credentials(self) -> None:
        """
        Obtains a new short-lived certificate and updates in-memory state.
        In SPIFFE mode, private keys are never persisted to disk.
        """
        creds = self.cert_manager.issue_workload_cert(self.did, ttl_minutes=_DEFAULT_CERT_TTL_MINUTES)
        self.private_key = creds["private_key"]
        self.cert = creds["cert"]
        self.cert_pem = creds["cert_pem"]
        if creds.get("spiffe_id"):
            self.spiffe_id = creds["spiffe_id"]

        if self._is_spiffe_mode:
            logger.info(f"[Identity] Rotated in-memory SPIFFE credentials for '{self.name}': {self.did}")
            return

        agent_dir = os.path.join(self.cert_dir, _safe_dirname(self.name))
        os.makedirs(agent_dir, exist_ok=True)
        key_path = os.path.join(agent_dir, "agent_key.pem")
        cert_path = os.path.join(agent_dir, "agent_cert.pem")

        with open(key_path, "wb") as f:
            f.write(self.private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption()
            ))
        with open(cert_path, "w") as f:
            f.write(self.cert_pem)
        logger.info(f"[Identity] Rotated credentials for '{self.name}': {self.did}")

    def get_public_key_pem(self) -> str:
        return self.cert_pem

    def sign_payload(self, payload: dict) -> str:
        """Signs a canonical JSON payload using RSA-PSS with SHA-256."""
        if not isinstance(self.private_key, rsa.RSAPrivateKey):
            raise TypeError("Expected RSAPrivateKey")
        canonical = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode('utf-8')
        signature = self.private_key.sign(
            canonical,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return signature.hex()

    def verify_signature(self, cert_pem: str, payload: dict, signature_hex: str) -> bool:
        """
        Verifies a payload signature against a trusted certificate (mTLS style).
        1. Validates the cert was issued by the shared CA.
        2. Verifies the RSA-PSS signature using the cert's public key.
        """
        try:
            if not self.cert_manager.verify_cert(cert_pem):
                return False

            from cryptography import x509
            cert = x509.load_pem_x509_certificate(cert_pem.encode('utf-8'))
            public_key = cert.public_key()
            if not isinstance(public_key, rsa.RSAPublicKey):
                return False

            canonical = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode('utf-8')
            signature = bytes.fromhex(signature_hex)

            public_key.verify(
                signature,
                canonical,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False


class PeerRegistry:
    """
    In a zero-trust mesh, peers are trusted only if they hold a valid
    certificate issued by the shared Walmerklx CA. No manual allowlist needed.
    """

    def __init__(self, cert_manager: CertManager):
        self.cert_manager = cert_manager

    def is_trusted(self, cert_pem: str) -> bool:
        """Trust is based solely on a valid mTLS certificate from the shared CA."""
        return self.cert_manager.verify_cert(cert_pem)


class MongoPeerRegistry(PeerRegistry):
    """
    A PeerRegistry that also synchronises agent naming with MongoDB Atlas.
    """

    def __init__(self, cert_manager: CertManager, mongo_uri: str, db_name: str = "walmerklx"):
        super().__init__(cert_manager)
        try:
            import pymongo
            self.client = pymongo.MongoClient(mongo_uri, serverSelectionTimeoutMS=2000)
            self.db = self.client[db_name]
            self.agents_collection = self.db["agents"]
            self.client.admin.command('ping')
            logger.info("Connected to MongoDB Atlas ANS successfully.")
        except ImportError:
            logger.warning("pymongo not installed. MongoDB ANS disabled.")
            self.client = None
        except Exception as e:
            logger.warning(f"Failed to connect to MongoDB Atlas: {e}")
            self.client = None

    def register_agent(self, did: str, public_key_pem: str) -> None:
        """Registers or updates an agent identity in MongoDB Atlas."""
        if self.client:
            try:
                self.agents_collection.update_one(
                    {"did": did},
                    {"$set": {
                        "public_key_pem": public_key_pem,
                        "last_seen": datetime.datetime.now(datetime.timezone.utc)
                    }},
                    upsert=True
                )
            except Exception as e:
                logger.error(f"MongoDB write error: {e}")

    def get_agent_pubkey(self, did: str) -> str | None:
        """Retrieves an agent's public key from MongoDB Atlas."""
        if self.client:
            doc = self.agents_collection.find_one({"did": did})
            if doc:
                return doc.get("public_key_pem")
        return None


def _safe_dirname(name: str) -> str:
    """Convert an agent name to a safe directory name."""
    return "".join(c if c.isalnum() or c in "_-." else "_" for c in name)
