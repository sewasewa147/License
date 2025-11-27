import json
import uuid
import datetime
import subprocess

from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature


# ---- Загрузка публичного ключа ----
def read_key():
    try:
        with open("public_key.pem", "rb") as f:
            return serialization.load_pem_public_key(f.read())
    except FileNotFoundError:
        print("public_key.pem не найден.")
        return None


# ---- Проверка подписи ----
def check_sig(pub, data_bytes, sign):
    try:
        sig = encode_dss_signature(sign["r"], sign["s"])
        pub.verify(sig, data_bytes, ec.ECDSA(hashes.SHA256()))
        return True
    except Exception:
        return False


# ---- Получение MAC устройства ----
def local_mac():
    raw = uuid.getnode()
    res = ':'.join(f"{(raw >> x) & 0xff:02x}" for x in range(40, -8, -8))
    return res.lower()


# ---- Поиск USB ключей ----
def usb_keys():
    found = []
    try:
        output = subprocess.check_output(
            ["wmic", "diskdrive", "get", "serialnumber"],
            stderr=subprocess.DEVNULL,
            encoding="cp866"
        )
        for line in output.splitlines():
            line = line.strip()
            if line and "SerialNumber" not in line:
                found.append(line)
    except Exception:
        pass
    return found


# ---- Загрузка license.key ----
def read_license():
    try:
        with open("license.key", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print("license.key не найден.")
        return None


# ---- Сериализация данных (должна совпадать с генератором) ----
def pack_json(d):
    return json.dumps(
        d,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    ).encode("utf-8")


# ---- Основная проверка ----
def validate_license():
    print("Проверка лицензии...")

    pub = read_key()
    if not pub:
        return False

    lic = read_license()
    if not lic:
        return False

    payload = lic.get("payload", {})
    sign = lic.get("signature", {})

    # Подпись
    if not check_sig(pub, pack_json(payload), sign):
        print("Подпись лицензии недействительна.")
        return False
    print("✓ Подпись проверена")

    # MAC
    need_mac = payload.get("mac", "").lower()
    mac_now = local_mac()

    if mac_now != need_mac:
        print("MAC-адрес не совпал.")
        print("Ожидалось:", need_mac)
        print("Есть:", mac_now)
        return False
    print("✓ MAC подходит")

    # USB
    need_usb = payload.get("usb")
    usb_now = usb_keys()

    if need_usb not in usb_now:
        print("USB-ключ не обнаружен.")
        print("Нужный:", need_usb)
        print("Найдены:", usb_now)
        return False
    print("✓ USB найден")

    # Срок
    try:
        exp = datetime.datetime.fromisoformat(
            payload["expires_at"].replace("Z", "")
        )
        if datetime.datetime.utcnow() > exp:
            print("Срок действия лицензии истёк.")
            return False
    except Exception:
        print("Ошибка чтения срока действия.")
        return False
    print("✓ Срок действия в порядке")

    print("\nЛицензия действительна.\n")
    return True
