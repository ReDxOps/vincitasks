import pytest

EXPECTED_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy": "default-src 'none'",
    "Cache-Control": "no-store",
    "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
    "Cross-Origin-Resource-Policy": "same-origin",
}


@pytest.mark.parametrize("route", ["/health", "/tasks", "/tasks/search?q=test", "/inexistant"])
def test_security_headers_present(client, route):
    """Vérifie que les en-têtes de sécurité HTTP sont présents sur toutes les réponses."""
    resp = client.get(route)
    for header, expected_value in EXPECTED_HEADERS.items():
        assert resp.headers.get(header) == expected_value
