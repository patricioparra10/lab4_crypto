from scapy.all import rdpcap, TCP, Raw
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

with open("clave_privada.pem", "rb") as f:
    private_key = serialization.load_pem_private_key(
        f.read(),
        password=None
    )

paquetes = rdpcap("transacciones_cifradas.pcap")

salt = None
encrypted_pin = None
paquetes_transacciones = []

for pkt in paquetes:
    if pkt.haslayer(TCP) and pkt.haslayer(Raw):
        payload = bytes(pkt[Raw].load)
        
        if payload.startswith(b"RSA_PIN|"):
            salt = payload[8:24]           # 16 bytes 
            encrypted_pin = payload[24:]   # 256 bytes 
        elif payload.startswith(b"AESGCM|"):
            paquetes_transacciones.append(payload)

pin_bytes = private_key.decrypt(
    encrypted_pin,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
)
print(f"[+] PIN recuperado: {pin_bytes.decode('utf-8')}")

kdf = Scrypt(
    salt=salt,
    length=32,
    n=2**14,
    r=8,
    p=1
)
aes_key = kdf.derive(pin_bytes)
print(f"[+] Clave AES derivada (hex): {aes_key.hex()}\n")

aesgcm = AESGCM(aes_key)
print(f"--- TRANSACCIONES RECUPERADAS ({len(paquetes_transacciones)} encontradas) ---")

for i, tx_payload in enumerate(paquetes_transacciones, 1):
    nonce = tx_payload[7:19]
    ciphertext = tx_payload[19:]
    
    try:
        mensaje_claro = aesgcm.decrypt(nonce, ciphertext, None)
        print(f"Transacción {i}: {mensaje_claro.decode('utf-8')}")
    except Exception as e:
        print(f"Transacción {i}: Error de autenticidad/descifrado -> {e}")
