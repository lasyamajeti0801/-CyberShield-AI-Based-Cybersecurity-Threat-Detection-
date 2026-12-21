"""Strict IP address and TCP/UDP port validation helpers for network telemetry."""
import ipaddress
from typing import Any, Dict


def validate_flow_record(record: Dict[str, Any]) -> Dict[str, Any]:
    """Validate IPv4/IPv6 addresses, port ranges [0..65535], and non-negative counters."""
    src_ip = str(record.get("source_ip", "")).strip()
    dst_ip = str(record.get("destination_ip", "")).strip()
    try:
        ipaddress.ip_address(src_ip)
        ipaddress.ip_address(dst_ip)
    except ValueError as exc:
        raise ValueError(f"Invalid IP address in flow record: {exc}") from exc

    for port_key in ("source_port", "destination_port"):
        if port_key in record and record[port_key] is not None:
            port = int(record[port_key])
            if not (0 <= port <= 65535):
                raise ValueError(f"{port_key} must be between 0 and 65535.")

    for count_key in ("src_bytes", "dst_bytes", "packet_count"):
        if count_key in record and record[count_key] is not None:
            val = int(record[count_key])
            if val < 0:
                raise ValueError(f"{count_key} must be non-negative.")

    return record
