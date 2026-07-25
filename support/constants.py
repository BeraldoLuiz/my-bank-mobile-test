from types import MappingProxyType

# App demo "My Bank" — pacote único para todos os ambientes (não há variantes stage/debug).
APP_PACKAGE = MappingProxyType(
    {
        "prod": "cf.projectspro.bank",
        "stage": "cf.projectspro.bank",
        "debug": "cf.projectspro.bank",
    }
)
