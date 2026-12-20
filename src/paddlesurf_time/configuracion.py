from decouple import config
from kazoo.client import KazooClient
from kazoo.exceptions import KazooException
from kazoo.handlers.threading import KazooTimeoutError

NIVEL_REGISTRO = "PADDLESURFTIME_NIVEL_REGISTRO"


def nivel_registro() -> str:
    direccion = config("PADDLESURFTIME_ZOOKEEPER", default=None)
    if direccion:
        zookeeper = KazooClient(hosts=direccion, timeout=1)
        try:
            zookeeper.start(timeout=1)
            return zookeeper.get(f"/{NIVEL_REGISTRO}")[0].decode()
        except (KazooTimeoutError, KazooException):
            pass
        finally:
            zookeeper.stop()
            zookeeper.close()
    return config(NIVEL_REGISTRO, default="INFO")
