import json
import datetime
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature, decode_dss_signature


# загрузка или создание приватного ключа
def get_private_key():
    priv_path = "private_key.pem"

    try:
        with open(priv_path, "rb") as f:
            key = serialization.load_pem_private_key(f.read(), password=None)
            print("Приватный ключ найден и загружен.")
            return key
    except Exception:
        # если файла нет — создаём новый
        print("Приватный ключ отсутствует, создаю новый...")

        key = ec.generate_private_key(ec.SECP256R1())

        with open(priv_path, "wb") as f:
            f.write(
                key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                )
            )

        # создаём также публичный ключ
        pub = key.public_key()
        with open("public_key.pem", "wb") as f:
            f.write(
                pub.public_bytes(
                    serialization.Encoding.PEM,
                    serialization.PublicFormat.SubjectPublicKeyInfo
                )
            )

        print("Созданы private_key.pem и public_key.pem.")

        return key


# сериализация данных лицензии
def serialize(data: dict) -> bytes:
    text = json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":")
    )
    return text.encode("utf-8")


# формирование содержимого лицензии
def build_license_data():
    print("Введите данные для лицензии:")

    owner = input("  Имя владельца: ")
    mac_addr = input("  MAC-адрес: ")
    usb_sn = input("  Серийный USB-ключа: ")

    term_days = int(input("  Длительность лицензии (дни): "))

    now = datetime.datetime.utcnow()
    exp = now + datetime.timedelta(days=term_days)

    return {
        "owner": owner,
        "mac": mac_addr,
        "usb": usb_sn,
        "issued_at": now.isoformat() + "Z",
        "expires_at": exp.isoformat() + "Z",
    }


# подпись данных
def make_signature(priv_key, raw_bytes):
    sig = priv_key.sign(raw_bytes, ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(sig)
    return {"r": r, "s": s}


# сохранение файла лицензии
def write_license(payload, signature):
    data = {"payload": payload, "signature": signature}

    with open("license.key", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print("Лицензия успешно сохранена в license.key")


# основной запуск
def main():
    print("=== Лицензионный генератор ===")

    key = get_private_key()
    pl = build_license_data()
    pl_raw = serialize(pl)
    sig = make_signature(key, pl_raw)

    write_license(pl, sig)


if __name__ == "__main__":
    main()
