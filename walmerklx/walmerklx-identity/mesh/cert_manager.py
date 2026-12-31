import os
import datetime
from typing import Optional
from cryptography.hazmat.primitives.asymmetric import rsa, padding as asym_padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.x509.oid import NameOID
from cryptography import x509

class CertManager:
    """
    Manages local CA and short-lived mTLS certificates for development/offline agents.

    In production or when SPIFFE_ENFORCE=true, local CA creation and on-disk private
    keys are strictly forbidden; use SpiffeCertManager instead.
    """
    def __init__(self, cert_dir: str = "certs", allow_local_ca: Optional[bool] = None):
        self.cert_dir = cert_dir
        self.ca_key_path = os.path.join(self.cert_dir, "ca_key.pem")
        self.ca_cert_path = os.path.join(self.cert_dir, "ca_cert.pem")

        self.ca_key: Optional[rsa.RSAPrivateKey] = None
        self.ca_cert: Optional[x509.Certificate] = None

        env = os.getenv("WALMERKLX_ENV", "").strip().lower()
        is_prod = env in ("prod", "production") or os.getenv("WALMERKLX_PROD", "").strip().lower() in ("1", "true", "yes", "production")
        spiffe_enforce = os.getenv("SPIFFE_ENFORCE", "").strip().lower() in ("1", "true", "yes", "on")

        # Subclasses (e.g. SpiffeCertManager) skip local CA generation when allow_local_ca=False
        if allow_local_ca is False:
            return
        if is_prod or spiffe_enforce:
            raise RuntimeError(
                "CRITICAL SECURITY ENFORCEMENT: Local CA (CertManager) is forbidden when "
                "WALMERKLX_ENV=production or SPIFFE_ENFORCE=true. Use SpiffeCertManager with SPIRE Workload API."
            )

        os.makedirs(self.cert_dir, exist_ok=True)
        self._load_or_generate_ca()
        
    def _load_or_generate_ca(self):
        if os.path.exists(self.ca_key_path) and os.path.exists(self.ca_cert_path):
            with open(self.ca_key_path, "rb") as f:
                loaded_key = serialization.load_pem_private_key(f.read(), password=None)
                if isinstance(loaded_key, rsa.RSAPrivateKey):
                    self.ca_key = loaded_key
            with open(self.ca_cert_path, "rb") as f:
                self.ca_cert = x509.load_pem_x509_certificate(f.read())
        else:
            self.ca_key = rsa.generate_private_key(public_exponent=65537, key_size=4096)
            subject = issuer = x509.Name([
                x509.NameAttribute(NameOID.COMMON_NAME, u"Walmerklx Local CA"),
            ])
            self.ca_cert = x509.CertificateBuilder().subject_name(
                subject
            ).issuer_name(
                issuer
            ).public_key(
                self.ca_key.public_key()
            ).serial_number(
                x509.random_serial_number()
            ).not_valid_before(
                datetime.datetime.now(datetime.timezone.utc)
            ).not_valid_after(
                datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=365)
            ).add_extension(
                x509.BasicConstraints(ca=True, path_length=None), critical=True,
            ).sign(self.ca_key, hashes.SHA256())
            
            with open(self.ca_key_path, "wb") as f:
                f.write(self.ca_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.TraditionalOpenSSL,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            with open(self.ca_cert_path, "wb") as f:
                f.write(self.ca_cert.public_bytes(serialization.Encoding.PEM))
                
    def issue_workload_cert(self, agent_id: str, ttl_minutes: int = 15):
        """
        Issues a short-lived cert for an agent.
        """
        if self.ca_cert is None or self.ca_key is None:
            raise RuntimeError("CA certificate or key not initialized")

        private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        subject = x509.Name([
            x509.NameAttribute(NameOID.COMMON_NAME, agent_id),
        ])
        
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            self.ca_cert.subject
        ).public_key(
            private_key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.datetime.now(datetime.timezone.utc)
        ).not_valid_after(
            datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=ttl_minutes)
        ).sign(self.ca_key, hashes.SHA256())
        
        return {
            "private_key": private_key,
            "cert": cert,
            "private_key_pem": private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption()
            ).decode('utf-8'),
            "cert_pem": cert.public_bytes(serialization.Encoding.PEM).decode('utf-8')
        }
        
    def verify_cert(self, cert_pem: str) -> bool:
        """
        Verifies that a certificate was signed by this CA and is not expired.
        Uses PKCS1v15 signature verification (RSA) consistent with how the
        CA signs certificates during issuance.
        """
        try:
            if self.ca_key is None:
                return False
            cert = x509.load_pem_x509_certificate(cert_pem.encode('utf-8'))
            hash_algo = cert.signature_hash_algorithm
            if hash_algo is None:
                return False
            self.ca_key.public_key().verify(
                cert.signature,
                cert.tbs_certificate_bytes,
                asym_padding.PKCS1v15(),
                hash_algo,
            )
            now = datetime.datetime.now(datetime.timezone.utc)
            not_before = cert.not_valid_before_utc if hasattr(cert, 'not_valid_before_utc') else cert.not_valid_before.replace(tzinfo=datetime.timezone.utc)
            not_after = cert.not_valid_after_utc if hasattr(cert, 'not_valid_after_utc') else cert.not_valid_after.replace(tzinfo=datetime.timezone.utc)
            if now < not_before or now > not_after:
                return False
            return True
        except Exception:
            return False
