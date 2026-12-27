"""Integration tests for the site shell: home, redirects, static files."""

import re

import pytest


class TestHomeRoute:
    def test_home_route_exists(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_home_route_returns_html(self, client):
        response = client.get("/")
        assert response.content_type.startswith("text/html")

    def test_home_page_contains_site_name(self, client):
        response = client.get("/")
        assert b"benkthomp" in response.data


class TestHomeIntro:
    def test_intro_comes_before_the_project_list(self, client):
        data = client.get("/").get_data(as_text=True)
        assert data.count("<h1>") == 1
        assert data.index("<h1>") < data.index("Enclosures</h2>")


class TestProjectsRedirect:
    def test_projects_redirects_home(self, client):
        response = client.get("/projects")
        assert response.status_code == 301
        assert response.headers["Location"].endswith("/")


class TestRemovedPages:
    @pytest.mark.parametrize("path", ["/roadmap", "/certifications"])
    def test_removed_pages_are_404_and_not_linked(self, client, path):
        assert client.get(path).status_code == 404
        assert f'href="{path}"' not in client.get("/").get_data(as_text=True)

    @pytest.mark.parametrize("path", ["/api/roadmap/auth", "/api/roadmap/toggle"])
    def test_removed_admin_api_is_404(self, client, path):
        assert client.post(path, json={}).status_code == 404


class TestHomeProjects:
    def test_home_links_repos_to_project_pages(self, client):
        data = client.get("/").data
        assert b'href="/projects/python-notes"' in data

    def test_home_lists_site_pages_first(self, client):
        data = client.get("/").data
        assert data.index(b"Gregory") < data.index(b"python-notes")


class TestStaticFiles:
    def test_static_css_accessible(self, client):
        response = client.get("/static/css/style.css")
        assert response.status_code == 200


class TestStaticVersioning:
    def test_static_urls_carry_a_version_that_busts_caches(self, client):
        data = client.get("/").get_data(as_text=True)
        assert re.search(r"/static/css/style\.css\?v=\d+", data)

    def test_versioned_static_file_still_served(self, client):
        assert client.get("/static/css/style.css?v=123").status_code == 200


class TestHomeSections:
    def test_sections_are_grouped_in_order(self, client):
        data = client.get("/").get_data(as_text=True)
        assert (
            data.index("Enclosures") < data.index("Packages") < data.index("Site</h2>")
        )
        assert data.index("Gregory") < data.index("python-clipboard")
        assert data.index("python-sdlc") < data.index('href="/projects/benkthomp"')

    def test_enclosures_show_latest_reading_or_a_placeholder(self, client):
        assert "No readings yet" in client.get("/").get_data(as_text=True)

    def test_packages_show_version_and_release_date(self, client, monkeypatch):
        import benkthomp.pypi as pypi

        monkeypatch.setattr(
            pypi, "_fetch", lambda n: {"version": "1.2.0", "released": "2026-04-02"}
        )
        data = client.get("/").get_data(as_text=True)
        assert "v1.2.0 · released 2026-04-02" in data

    def test_missing_pypi_data_does_not_break_the_page(self, client):
        data = client.get("/").get_data(as_text=True)
        assert "Version unavailable" in data
