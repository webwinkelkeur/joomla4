import pytest
import requests
from bs4 import BeautifulSoup

ADMIN = 'http://127.0.0.1:8080/administrator/index.php'


@pytest.fixture(scope='session')
def admin():
    with requests.Session() as client:
        response = client.get(ADMIN, timeout=15)
        response.raise_for_status()
        page = BeautifulSoup(response.content, 'html.parser')
        login = page.select_one('input[name=username]').find_parent('form')
        fields = {
            field['name']: field.get('value', '')
            for field in login.select('input[type=hidden][name]')
        }
        fields.update(username='tester', passwd='Testing-Only-123')
        response = client.post(ADMIN, data=fields, timeout=15)
        response.raise_for_status()
        assert not BeautifulSoup(response.content, 'html.parser').select_one('input[name=username]')
        yield client


@pytest.fixture(scope='session')
def config_url():
    return ADMIN + '?option=com_webwinkelkeur'
