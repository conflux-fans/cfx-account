from cfx_address import Base32Address
from cfx_account import Account
from cfx_account.transactions.cip1559_transactions import CIP1559Transaction
from tests.test_utils import assert_hex_equal

signed_cip1559_transaction_dict = {
    "type": 2,
    "nonce": 100,
    "maxPriorityFeePerGas": 100,
    "maxFeePerGas": 100,
    "gas": 100,
    "to": Base32Address("0x19578CF3c71eaB48cF810c78B5175d5c9E6Ef441", 10),
    "value": 100,
    "data": "Hello, World".encode('utf-8'),
    "storageLimit": 100,
    "epochHeight": 100,
    "chainId": 100,
    "accessList": [
        {
            "address": Base32Address("0x19578CF3c71eaB48cF810c78B5175d5c9E6Ef441", 10),
            "storageKeys": [
                "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef"
            ],
        }
    ],
    "r": 1,
    "s": 1,
    "v": 0,
    # "hash_without_sig": "0x3da56dbe2b76c41135c2429f3035cd79b1abb68902cf588075c30d4912e71cf3",
    # "raw": "63667802f869f864646464649419578cf3c71eab48cf810c78b5175d5c9e6ef441646464648c48656c6c6f2c20576f726c64f838f79419578cf3c71eab48cf810c78b5175d5c9e6ef441e1a01234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef800101",
}

unsigned_cip1559_transaction_dict = {
    "type": 2,
    "nonce": 100,
    "maxPriorityFeePerGas": 100,
    "maxFeePerGas": 100,
    "gas": 100,
    "to": Base32Address("0x19578CF3c71eaB48cF810c78B5175d5c9E6Ef441", 10),
    "value": 100,
    "data": "Hello, World".encode('utf-8'),
    "storageLimit": 100,
    "epochHeight": 100,
    "chainId": 100,
    "accessList": [
        {
            "address": Base32Address("0x19578CF3c71eaB48cF810c78B5175d5c9E6Ef441", 10),
            "storageKeys": [
                "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef"
            ],
        }
    ]
    # "hash_without_sig": "0x3da56dbe2b76c41135c2429f3035cd79b1abb68902cf588075c30d4912e71cf3",
    # "raw": "63667802f869f864646464649419578cf3c71eab48cf810c78b5175d5c9e6ef441646464648c48656c6c6f2c20576f726c64f838f79419578cf3c71eab48cf810c78b5175d5c9e6ef441e1a01234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef800101",
}


def test_cip1559_transaction_hashing_and_encoding():
    cip1559_transaction = CIP1559Transaction(signed_cip1559_transaction_dict)
    assert_hex_equal(
        cip1559_transaction.hash(),
        "3da56dbe2b76c41135c2429f3035cd79b1abb68902cf588075c30d4912e71cf3"
    )
    assert_hex_equal(
        cip1559_transaction.encode(),
        "63667802f869f864646464649419578cf3c71eab48cf810c78b5175d5c9e6ef441646464648c48656c6c6f2c20576f726c64f838f79419578cf3c71eab48cf810c78b5175d5c9e6ef441e1a01234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef800101"
    )

def test_signing_cip1559_transaction():
    acct = Account.create()
    raw_tx = acct.sign_transaction(unsigned_cip1559_transaction_dict).raw_transaction
    assert raw_tx


def test_cip1559_transaction_requires_chain_id():
    import pytest

    acct = Account.create()
    tx_without_chain_id = {
        k: v for k, v in unsigned_cip1559_transaction_dict.items() if k != "chainId"
    }
    with pytest.raises(ValueError, match="chainId"):
        acct.sign_transaction(tx_without_chain_id)


def test_cip1559_rejects_unprefixed_decimal_strings():
    import pytest

    acct = Account.create()
    cases = [
        ("value", "1000000000000000000"),
        ("maxFeePerGas", "2000000000"),
        ("maxPriorityFeePerGas", "1000000000"),
        ("gas", "21000"),
        ("nonce", "10"),
        ("storageLimit", "100"),
        ("epochHeight", "100000"),
        ("chainId", "1029"),
        ("type", "2"),
    ]
    for field, bad_value in cases:
        tx = dict(unsigned_cip1559_transaction_dict, **{field: bad_value})
        with pytest.raises(TypeError, match="Transaction had invalid fields") as exc:
            acct.sign_transaction(tx)
        assert field in str(exc.value)

    for field, bad_value in [("type", "2"), ("value", "1000000000000000000"), ("v", "0"), ("r", "1"), ("s", "1")]:
        tx = dict(signed_cip1559_transaction_dict, **{field: bad_value})
        with pytest.raises(TypeError, match="Transaction had invalid fields") as exc:
            CIP1559Transaction(tx)
        assert field in str(exc.value)


def test_cip1559_rejects_bool_numeric_fields():
    import pytest

    acct = Account.create()
    for field in ("value", "type"):
        tx = dict(unsigned_cip1559_transaction_dict, **{field: True})
        with pytest.raises(TypeError, match="Transaction had invalid fields"):
            acct.sign_transaction(tx)


def test_cip1559_accepts_int_and_prefixed_hex_fields():
    from cfx_utils.types import CFX, Drip

    acct = Account.create()
    int_tx = {
        "type": 2,
        "nonce": 10,
        "maxPriorityFeePerGas": 1_000_000_000,
        "maxFeePerGas": 2_000_000_000,
        "gas": 21_000,
        "to": Base32Address("0x19578CF3c71eaB48cF810c78B5175d5c9E6Ef441", 10),
        "value": 1_000_000_000_000_000_000,
        "data": b"",
        "storageLimit": 0,
        "epochHeight": 100_000,
        "chainId": 1029,
        "accessList": [],
    }
    hex_tx = {
        **int_tx,
        "type": "0x2",
        "nonce": hex(int_tx["nonce"]),
        "maxPriorityFeePerGas": hex(int_tx["maxPriorityFeePerGas"]),
        "maxFeePerGas": hex(int_tx["maxFeePerGas"]),
        "gas": hex(int_tx["gas"]),
        "value": hex(int_tx["value"]),
        "storageLimit": hex(int_tx["storageLimit"]),
        "epochHeight": hex(int_tx["epochHeight"]),
        "chainId": hex(int_tx["chainId"]),
    }
    token_tx = {
        **int_tx,
        "value": CFX(1),
        "maxPriorityFeePerGas": Drip(1_000_000_000),
        "maxFeePerGas": Drip(2_000_000_000),
    }

    signed_int = acct.sign_transaction(dict(int_tx))
    signed_hex = acct.sign_transaction(dict(hex_tx))
    signed_token = acct.sign_transaction(dict(token_tx))
    assert signed_hex.raw_transaction == signed_int.raw_transaction
    assert signed_token.raw_transaction == signed_int.raw_transaction

    decoded = CIP1559Transaction._signed_transaction_serializer.from_bytes(
        bytes(signed_hex.raw_transaction[4:])
    )
    assert decoded.tx_meta.value == 1_000_000_000_000_000_000

    signed_dict_hex_vrs = dict(hex_tx, v="0x0", r="0x1", s="0x1")
    assert CIP1559Transaction(signed_dict_hex_vrs).vrs() == (0, 1, 1)

