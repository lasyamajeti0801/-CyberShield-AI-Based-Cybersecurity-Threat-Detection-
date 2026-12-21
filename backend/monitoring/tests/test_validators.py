"""Tests for strict network flow record validators."""
import pytest
from monitoring.validators import validate_flow_record


def test_validate_flow_record_accepts_valid_ipv4_and_ipv6():
    rec = validate_flow_record(
        {
            "source_ip": "10.0.1.5",
            "destination_ip": "2001:db8::1",
            "source_port": 51234,
            "destination_port": 443,
            "src_bytes": 1200,
        }
    )
    assert rec["destination_port"] == 443


def test_validate_flow_record_rejects_bad_ip_and_port():
    with pytest.raises(ValueError):
        validate_flow_record({"source_ip": "999.999.1.1", "destination_ip": "10.0.0.1"})
    with pytest.raises(ValueError):
        validate_flow_record(
            {"source_ip": "10.0.0.1", "destination_ip": "10.0.0.2", "destination_port": 70000}
        )
