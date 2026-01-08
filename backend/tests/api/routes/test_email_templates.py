
from fastapi.testclient import TestClient
from sqlmodel import Session
from app.core.config import settings
from app.email.persistence.models import EmailTemplate
from app.email.presentation.schemas import EmailTemplateCreate
from tests.utils.utils import random_lower_string

def test_read_templates(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    # Create template
    name = random_lower_string()
    slug = random_lower_string()
    subject = random_lower_string()
    html_content = random_lower_string()
    
    template_in = EmailTemplateCreate(
        name=name,
        slug=slug,
        subject=subject,
        html_content=html_content
    )
    db_obj = EmailTemplate.model_validate(template_in)
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)

    r = client.get(
        f"{settings.API_V1_STR}/templates/",
        headers=superuser_token_headers,
    )
    assert r.status_code == 200
    data = r.json()
    assert "data" in data
    assert "count" in data
    assert data["count"] >= 1
    assert any(t["slug"] == slug for t in data["data"])

def test_read_templates_search(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    name = random_lower_string()
    slug = random_lower_string()
    template_in = EmailTemplateCreate(
        name=name, slug=slug, subject="test", html_content="test"
    )
    db_obj = EmailTemplate.model_validate(template_in)
    db.add(db_obj)
    db.commit()

    r = client.get(
        f"{settings.API_V1_STR}/templates/",
        headers=superuser_token_headers,
        params={"q": slug}
    )
    assert r.status_code == 200
    data = r.json()
    # It might match multiple if random strings collide, but at least ours should be there
    assert any(t["slug"] == slug for t in data["data"])

def test_read_templates_sorting(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    # Create two templates with unique names to test sorting
    # We use prefixes to ensure they are distinct
    unique_id = random_lower_string()
    name1 = f"aaaaa_{unique_id}"
    slug1 = random_lower_string()
    t1 = EmailTemplate(name=name1, slug=slug1, subject="s", html_content="c")
    
    name2 = f"zzzzz_{unique_id}"
    slug2 = random_lower_string()
    t2 = EmailTemplate(name=name2, slug=slug2, subject="s", html_content="c")
    
    db.add(t1)
    db.add(t2)
    db.commit()

    # Sort asc
    r = client.get(
        f"{settings.API_V1_STR}/templates/",
        headers=superuser_token_headers,
        params={"sort": "name"}
    )
    assert r.status_code == 200
    data = r.json()
    
    # Extract only our test templates
    found_names = [t["name"] for t in data["data"] if t["name"] in [name1, name2]]
    # They might not both be in the first page if default limit is small, but default limit is 100
    if len(found_names) == 2:
        assert found_names == [name1, name2]

    # Sort desc
    r = client.get(
        f"{settings.API_V1_STR}/templates/",
        headers=superuser_token_headers,
        params={"sort": "-name"}
    )
    assert r.status_code == 200
    data = r.json()
    found_names = [t["name"] for t in data["data"] if t["name"] in [name1, name2]]
    if len(found_names) == 2:
        assert found_names == [name2, name1]
