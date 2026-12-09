$cert = New-SelfSignedCertificate -Type CodeSigningCert -Subject "CN=Worldekov, O=Worldekov Ecosphere, C=US" -KeyUsage DigitalSignature -FriendlyName "Worldekov Code Signing" -CertStoreLocation "Cert:\CurrentUser\My" -NotAfter (Get-Date).AddYears(5)
$password = ConvertTo-SecureString -String "Worldekov2026!" -Force -AsPlainText
Export-PfxCertificate -Cert $cert -FilePath "certs\worldekov-signing.pfx" -Password $password
Write-Output "Certificate created successfully at certs\worldekov-signing.pfx"

