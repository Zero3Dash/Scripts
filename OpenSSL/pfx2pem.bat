REM
REM Usage: pfx2pem.bat C:\u005ccerts\u005cgns3.pfx
REM
REM Outputs, written next to the PFX: gns3.key, gns3.pem, gns3.server-ca.pem.
REM
REM Notes:
REM
REM .crt and .pem are the same PEM format, so the separate .crt and x509 -outform PEM conversion steps are redundant. Piping x509 strips the Bag Attributes header in one pass.
REM The password is entered once and passed through an environment variable, which removes the repeated prompts.
REM -traditional on rsa produces the BEGIN RSA PRIVATE KEY format. It requires OpenSSL 3.x. On 1.1.x, remove it, since that version outputs this format by default.
REM The rsa -text dump to .key.pem is omitted. It appends a human-readable text dump to the key file, which most consumers do not need. Add -text to the first line if required.
REM PFX files created with legacy encryption (RC2/3DES) fail on OpenSSL 3.x. Add -legacy to each pkcs12 call.
REM To add the password to PowerShell history only on request, the batch set /p echoes input. For hidden input, supply the password via set PFXPASS=... before running and remove the set /p line.
REM

@echo off
setlocal
set "SSL=C:\u005cProgram Files\u005cOpenSSL-Win64\u005cbin\u005copenssl.exe"
set "PFX=%~1"
set "OUT=%~dpn1"
set /p "PFXPASS=PFX password: "

"%SSL%" pkcs12 -in "%PFX%" -passin env:PFXPASS -nocerts -nodes | "%SSL%" rsa -traditional -out "%OUT%.key"
"%SSL%" pkcs12 -in "%PFX%" -passin env:PFXPASS -clcerts -nokeys | "%SSL%" x509 -out "%OUT%.pem"
REM No x509 filter here: x509 would keep only the first cert of a multi-cert chain.
"%SSL%" pkcs12 -in "%PFX%" -passin env:PFXPASS -cacerts -nokeys -out "%OUT%.server-ca.pem"

set "PFXPASS="
