# Analisis-Criptografico-RSA-AESGCM

Laboratorio de criptografía aplicada para el curso de Seguridad de la Información y Criptografía. Levanta un servidor SSH en Docker con una configuración de algoritmos específica y, por otro lado, descifra una captura de tráfico (`.pcap`) en la que un PIN viaja cifrado con RSA-OAEP y una serie de transacciones viajan cifradas con AES-GCM, usando una clave derivada de ese PIN con Scrypt.

## Contenido

| Archivo | Descripción |
|---|---|
| `Dockerfile` | Construye una imagen de Ubuntu 24.04 con un servidor OpenSSH configurado para el laboratorio. |
| `sshd_config` | Configuración del servidor: fuerza el intercambio de llaves `curve25519-sha256`, cifrado `aes256-ctr`, MAC `hmac-sha2-256` y llave de host `ed25519`. |
| `RSA_PIN.py` | Lee una captura de tráfico y una llave privada RSA, recupera un PIN cifrado con RSA-OAEP, deriva una clave AES con Scrypt a partir de ese PIN, y descifra con ella las transacciones cifradas con AES-GCM encontradas en la captura. |

## Requisitos

- Docker
- Python 3 con los paquetes `scapy` y `cryptography`: `pip install scapy cryptography`
- Una captura `transacciones_cifradas.pcap` y la llave privada `clave_privada.pem` correspondientes al escenario del laboratorio

## Uso

### 1. Levantar el servidor SSH

```bash
docker build -t lab-ssh .
docker run -d -p 2222:22 lab-ssh
```

### 2. Recuperar el PIN y descifrar las transacciones

Con `clave_privada.pem` y `transacciones_cifradas.pcap` en el mismo directorio que el script:

```bash
python3 RSA_PIN.py
```

El script separa los paquetes de la captura en dos grupos según su contenido: uno marcado `RSA_PIN|`, del que extrae el salt y el PIN cifrado, y otros marcados `AESGCM|`, que corresponden a las transacciones. Descifra el PIN con la llave privada RSA (OAEP), deriva con él una clave AES de 256 bits usando Scrypt y esa misma sal, y finalmente usa esa clave para descifrar y verificar cada transacción con AES-GCM.

## Notas

- Proyecto académico, desarrollado con fines educativos para entender el flujo RSA → derivación de clave → cifrado simétrico autenticado, y cómo inspeccionar ese flujo con captura de tráfico.
- La configuración del `Dockerfile` y `sshd_config` (contraseña fija, `PermitRootLogin yes`) es intencionalmente débil para fines del laboratorio y no debe usarse como referencia para un servidor real.
