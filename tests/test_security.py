from pathlib import Path


def test_search_sql_injection_returns_no_tasks(client):
    """Une payload d'injection SQL ne doit pas contourner le filtre LIKE."""
    client.post("/tasks", json={"title": "Tâche légitime"})

    resp = client.get("/tasks/search", query_string={"q": "' OR '1'='1"})
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_import_yaml_rejects_arbitrary_python_object(client):
    """Un document YAML contenant !!python/object/apply doit être refusé (400)."""
    payload = "!!python/object/apply:os.system ['echo pwned']"

    resp = client.post(
        "/tasks/import",
        data=payload,
        content_type="application/x-yaml",
    )
    assert resp.status_code == 400


def test_wsgi_no_debug_and_no_all_interfaces():
    """Le serveur de développement ne doit pas activer debug=True ni écouter sur 0.0.0.0."""
    wsgi_src = Path("wsgi.py").read_text(encoding="utf-8")

    assert "debug=True" not in wsgi_src
    assert 'host="0.0.0.0"' not in wsgi_src
    assert "host='0.0.0.0'" not in wsgi_src
